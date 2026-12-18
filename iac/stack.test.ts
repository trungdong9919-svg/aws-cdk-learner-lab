import assert from 'node:assert/strict';
import { test } from 'node:test';
import { App } from 'aws-cdk-lib';
import { Match, Template } from 'aws-cdk-lib/assertions';
import { ApplicationStack, FoundationStack } from './stack';

test('foundation creates an isolated network and private S3 bucket', () => {
  const template = Template.fromStack(new FoundationStack(new App(), 'FoundationTest'));
  template.resourceCountIs('AWS::EC2::VPC', 1);
  template.resourceCountIs('AWS::EC2::Subnet', 2);
  template.resourceCountIs('AWS::EC2::NatGateway', 0);
  template.resourceCountIs('AWS::EC2::InternetGateway', 0);
  template.resourceCountIs('AWS::IAM::Role', 0);
  template.hasResourceProperties('AWS::S3::Bucket', {
    PublicAccessBlockConfiguration: {
      BlockPublicAcls: true, BlockPublicPolicy: true, IgnorePublicAcls: true, RestrictPublicBuckets: true,
    },
    Tags: Match.arrayWith([
      { Key: 'Owner', Value: { Ref: 'Owner' } }, { Key: 'Project', Value: 'CdkLearnerLab' },
    ]),
  });
  assert.equal(template.toJSON().Parameters.BootstrapVersion, undefined);
});

test('application uses LabRole, authenticated routes and a DynamoDB endpoint', () => {
  const template = Template.fromStack(new ApplicationStack(new App(), 'ApplicationTest'));
  template.resourceCountIs('AWS::IAM::Role', 0);
  template.resourceCountIs('AWS::ApiGatewayV2::Route', 3);
  template.hasResourceProperties('AWS::Lambda::Function', {
    Role: { 'Fn::Sub': 'arn:${AWS::Partition}:iam::${AWS::AccountId}:role/LabRole' },
    Code: { ZipFile: Match.stringLikeRegexp('def handler') },
    Handler: 'index.handler',
    VpcConfig: { SubnetIds: { Ref: 'SubnetIds' } },
  });
  const routes = Object.values(template.findResources('AWS::ApiGatewayV2::Route'));
  assert.ok(routes.every(route => route.Properties.AuthorizationType === 'AWS_IAM'));
  assert.deepEqual(routes.map(route => route.Properties.RouteKey).sort(),
    ['GET /health', 'GET /notes/{id}', 'PUT /notes/{id}']);
  template.hasResourceProperties('AWS::EC2::VPCEndpoint', { VpcEndpointType: 'Gateway' });
  template.hasResourceProperties('AWS::DynamoDB::Table', { BillingMode: 'PAY_PER_REQUEST' });
  template.hasResourceProperties('AWS::Logs::LogGroup', { RetentionInDays: 7 });
  template.resourceCountIs('AWS::CloudWatch::Alarm', 1);
  assert.equal(template.toJSON().Parameters.BootstrapVersion, undefined);
});
