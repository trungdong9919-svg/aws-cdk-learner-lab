import { App } from 'aws-cdk-lib';
import { ApplicationStack, FoundationStack } from './stack';

const app = new App();
new FoundationStack(app, 'CdkLabFoundation');
new ApplicationStack(app, 'CdkLabApplication');
