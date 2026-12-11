import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import {
  Aws, BootstraplessSynthesizer, CfnOutput, CfnParameter, CfnRule, Duration, Fn, RemovalPolicy,
  Stack, Tags, aws_apigatewayv2 as apigw, aws_cloudwatch as cloudwatch,
  aws_dynamodb as dynamodb, aws_ec2 as ec2, aws_lambda as lambda,
  aws_logs as logs, aws_s3 as s3,
} from 'aws-cdk-lib';
import { Construct } from 'constructs';

class LabStack extends Stack {
  constructor(scope: Construct, id: string, description: string) {
    super(scope, id, { description, synthesizer: new BootstraplessSynthesizer() });
    const owner = new CfnParameter(this, 'Owner', {
      type: 'String', minLength: 1, maxLength: 64, allowedPattern: '[A-Za-z0-9_.-]+',
      description: 'Project owner label for resource tags',
    });
    Tags.of(this).add('Project', 'CdkLearnerLab');
    Tags.of(this).add('Owner', owner.valueAsString, { excludeResourceTypes: ['aws:cdk:stack'] });
    new CfnRule(this, 'AllowedLearnerLabRegion', {
      assertions: [{
        assert: Fn.conditionOr(
          Fn.conditionEquals(Aws.REGION, 'us-east-1'),
          Fn.conditionEquals(Aws.REGION, 'us-west-2'),
        ),
        assertDescription: 'Use only us-east-1 or us-west-2.',
      }],
    });
  }
}

export class FoundationStack extends LabStack {
  constructor(scope: Construct, id: string) {
    super(scope, id, 'Week 1: VPC, isolated subnets and private artifacts bucket');
    const vpc = new ec2.Vpc(this, 'LabVpc', {
      ipAddresses: ec2.IpAddresses.cidr('10.10.0.0/16'),
      maxAzs: 2,
      natGateways: 0,
      restrictDefaultSecurityGroup: false,
      subnetConfiguration: [{
        name: 'Isolated', subnetType: ec2.SubnetType.PRIVATE_ISOLATED, cidrMask: 24,
      }],
    });
    const artifacts = new s3.Bucket(this, 'Artifacts', {
      blockPublicAccess: s3.BlockPublicAccess.BLOCK_ALL,
      encryption: s3.BucketEncryption.S3_MANAGED,
      enforceSSL: true,
      removalPolicy: RemovalPolicy.DESTROY,
      lifecycleRules: [{ abortIncompleteMultipartUploadAfter: Duration.days(1) }],
    });
    new CfnOutput(this, 'VpcId', { value: vpc.vpcId });
    new CfnOutput(this, 'SubnetIds', { value: Fn.join(',', vpc.isolatedSubnets.map(s => s.subnetId)) });
    new CfnOutput(this, 'RouteTableIds', {
      value: Fn.join(',', vpc.isolatedSubnets.map(s => s.routeTable.routeTableId)),
    });
    new CfnOutput(this, 'ArtifactsBucket', { value: artifacts.bucketName });
  }
}

export class ApplicationStack extends LabStack {
  constructor(scope: Construct, id: string) {
    super(scope, id, 'Serverless Notes API: HTTP API, Lambda, DynamoDB and CloudWatch');
    const vpcId = new CfnParameter(this, 'VpcId', { type: 'AWS::EC2::VPC::Id' });
    const subnetIds = new CfnParameter(this, 'SubnetIds', { type: 'List<AWS::EC2::Subnet::Id>' });
    const routeTableIds = new CfnParameter(this, 'RouteTableIds', { type: 'CommaDelimitedList' });
    const table = new dynamodb.CfnTable(this, 'Notes', {
      billingMode: 'PAY_PER_REQUEST',
      attributeDefinitions: [{ attributeName: 'id', attributeType: 'S' }],
      keySchema: [{ attributeName: 'id', keyType: 'HASH' }],
    });
    const endpoint = new ec2.CfnVPCEndpoint(this, 'DynamoEndpoint', {
      vpcId: vpcId.valueAsString, vpcEndpointType: 'Gateway',
      serviceName: Fn.sub('com.amazonaws.${AWS::Region}.dynamodb'),
      routeTableIds: routeTableIds.valueAsList,
      policyDocument: {
        Version: '2012-10-17',
        Statement: [{
          Effect: 'Allow', Principal: '*',
          Action: ['dynamodb:GetItem', 'dynamodb:PutItem'], Resource: table.attrArn,
        }],
      },
    });
    const securityGroup = new ec2.CfnSecurityGroup(this, 'LambdaSecurityGroup', {
      groupDescription: 'HTTPS egress from Lambda isolated subnets; no inbound rules',
      vpcId: vpcId.valueAsString,
      securityGroupEgress: [{ ipProtocol: 'tcp', fromPort: 443, toPort: 443, cidrIp: '0.0.0.0/0' }],
    });

    const functionName = Fn.sub('${AWS::StackName}-api');
    const logGroup = new logs.LogGroup(this, 'FunctionLogs', {
      logGroupName: Fn.join('', ['/aws/lambda/', functionName]),
      retention: logs.RetentionDays.ONE_WEEK,
      removalPolicy: RemovalPolicy.DESTROY,
    });
    const handler = new lambda.CfnFunction(this, 'Handler', {
      functionName, runtime: 'python3.12', handler: 'index.handler',
      role: Fn.sub('arn:${AWS::Partition}:iam::${AWS::AccountId}:role/LabRole'),
      code: { zipFile: readFileSync(join(__dirname, '..', 'app', 'handler.py'), 'utf8') },
      memorySize: 128, timeout: 10,
      environment: { variables: { TABLE_NAME: table.ref } },
      vpcConfig: { subnetIds: subnetIds.valueAsList, securityGroupIds: [securityGroup.attrGroupId] },
    });
    handler.node.addDependency(endpoint, logGroup);

    const api = new apigw.CfnApi(this, 'Api', { name: Aws.STACK_NAME, protocolType: 'HTTP' });
    const integration = new apigw.CfnIntegration(this, 'Integration', {
      apiId: api.ref, integrationType: 'AWS_PROXY', integrationUri: handler.attrArn,
      integrationMethod: 'POST', payloadFormatVersion: '2.0',
    });
    for (const [logicalId, routeKey, path] of [
      ['Health', 'GET /health', 'GET/health'],
      ['Read', 'GET /notes/{id}', 'GET/notes/*'],
      ['Write', 'PUT /notes/{id}', 'PUT/notes/*'],
    ]) {
      const permission = new lambda.CfnPermission(this, `${logicalId}Invoke`, {
        action: 'lambda:InvokeFunction', functionName: handler.ref,
        principal: 'apigateway.amazonaws.com',
        sourceArn: Fn.sub('arn:${AWS::Partition}:execute-api:${AWS::Region}:${AWS::AccountId}:${ApiId}/*/' + path, {
          ApiId: api.ref,
        }),
      });
      const route = new apigw.CfnRoute(this, logicalId, {
        apiId: api.ref, routeKey, authorizationType: 'AWS_IAM',
        target: Fn.join('', ['integrations/', integration.ref]),
      });
      route.node.addDependency(permission);
    }
    new apigw.CfnStage(this, 'DefaultStage', {
      apiId: api.ref, stageName: '$default', autoDeploy: true,
      defaultRouteSettings: { throttlingRateLimit: 5, throttlingBurstLimit: 10 },
    });
    new cloudwatch.Alarm(this, 'LambdaErrors', {
      metric: new cloudwatch.Metric({
        namespace: 'AWS/Lambda', metricName: 'Errors', statistic: 'Sum',
        dimensionsMap: { FunctionName: functionName }, period: Duration.minutes(5),
      }),
      threshold: 1, evaluationPeriods: 1,
      treatMissingData: cloudwatch.TreatMissingData.NOT_BREACHING,
    });
    new CfnOutput(this, 'ApiUrl', { value: api.attrApiEndpoint });
    new CfnOutput(this, 'TableName', { value: table.ref });
  }
}
