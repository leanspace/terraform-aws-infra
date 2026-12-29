# terraform-aws-infra

[![Terraform Registry](https://img.shields.io/badge/terraform-registry-7B42BC?logo=terraform&logoColor=white)](https://registry.terraform.io/modules/leanspace/infra/aws/latest)
[![Release](https://github.com/leanspace/terraform-aws-infra/actions/workflows/release.yml/badge.svg)](https://github.com/leanspace/terraform-aws-infra/actions/workflows/release.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

AWS infrastructure for the Leanspace platform: ACM, Aurora Postgres, EKS, networking (VPC),
OpenSearch, and S3, as a **single Terraform root with a single state**.

## Usage

This is a **deployable root** (its own state, one per environment), not a typical reusable
module - clone the repo, add an `environment-tfvars/<environment_name>.tfvars` file (copy
one of the `.tfvars.example` templates in that directory to get started), then:

```bash
terraform init \
  -backend-config="address=<your backend address>/aws/<environment_name>/platform/infra" \
  -backend-config="lock_address=<your backend address>/aws/<environment_name>/platform/infra" \
  -backend-config="unlock_address=<your backend address>/aws/<environment_name>/platform/infra" \
  -backend-config="lock_method=POST" \
  -backend-config="unlock_method=DELETE"

terraform apply \
  -var="environment=<environment_name>" \
  -var="profile=leanspace-aws" \
  -var="vault_customer=<customer>" \
  -var="aws_region=eu-central-1" \
  -var-file="environment-tfvars/<environment_name>.tfvars"
```

## Vault exports

When `enable_vault_export` is true (the default), supply `vault_customer` explicitly.
Exports use the existing KV v2 mount `infrastructure` and the logical path
`<customer>/<provider>/<environment>/<parameter>`; `vault_provider` defaults to `aws`
and can be overridden. These segments are independent of `profile`; customer, provider,
and environment must each start with a lowercase letter or digit and contain only
lowercase letters, digits, or hyphens.
With exports disabled, `vault_customer` can be omitted. The mount and Vault access
policies must already exist; this root does not provision them.

**Migration:** Existing managed exports formerly used `leanspace/<profile>/<environment>/<parameter>`.
Changing mount/path can cause replacement or deletion of old managed secrets. Inventory
consumers, policies and state ownership, arrange a separately approved cutover that
preserves old paths until the new paths are verified, and review a plan before applying.
This configuration does not copy data or migrate state. Terraform state can contain
secret values and must be protected. No migration or apply is performed by this change.

## Disabling a component

- `enable_networking` (default `true`) - skips VPC creation
- `enable_acm` (default `true`) - skips the ACM certificate
- `enable_database` (default `true`) - skips Aurora Postgres
- `enable_opensearch` (default `true`) - skips the OpenSearch domain

`enable_networking` matters most: set it to `false` and pass an existing VPC via `vpc_id` /
`private_subnets` / `public_subnets` to reuse one instead of creating a new one (e.g.
migrating into an account whose VPC already exists from elsewhere) - a validation rule
enforces that `vpc_id` is set whenever `enable_networking` is `false`.

EKS has no toggle (always deployed), and S3 is already opt-in per bucket (see below), so
neither needs one.

## Enabling an S3 bucket

Every bucket this component knows about (see `local.known_bucket_names` in `s3.tf`)
defaults to disabled. To turn specific ones on for an environment, add an entry to that
environment's tfvars that sets `s3_buckets`, keyed by the known bucket's name:

```hcl
s3_buckets = {
  # Turn on a known bucket, keeping all its other defaults (versioning,
  # encryption, etc.) as-is.
  "logs-chunks" = {
    enabled = true
  }

  # A brand-new, ad-hoc bucket this component doesn't know about by
  # default -- any key that isn't one of the known bucket names works the
  # same way.
  "my-custom-exports" = {
    enabled       = true
    name          = "totally-custom-bucket-name"
    sse_algorithm = "AES256"
    policy_json = jsonencode({
      Version   = "2012-10-17"
      Statement = []
    })
  }
}
```

<!-- BEGIN_TF_DOCS -->
## Requirements

| Name | Version |
| ---- | ------- |
| <a name="requirement_archive"></a> [archive](#requirement\_archive) | 2.7.1 |
| <a name="requirement_aws"></a> [aws](#requirement\_aws) | 5.95.0 |
| <a name="requirement_http"></a> [http](#requirement\_http) | 3.4.5 |
| <a name="requirement_time"></a> [time](#requirement\_time) | 0.13.1 |
| <a name="requirement_vault"></a> [vault](#requirement\_vault) | 5.0.0 |

## Providers

| Name | Version |
| ---- | ------- |
| <a name="provider_aws"></a> [aws](#provider\_aws) | 5.95.0 |
| <a name="provider_http"></a> [http](#provider\_http) | 3.4.5 |
| <a name="provider_time"></a> [time](#provider\_time) | 0.13.1 |

## Modules

| Name | Source | Version |
| ---- | ------ | ------- |
| <a name="module_agnostk_certificate"></a> [agnostk\_certificate](#module\_agnostk\_certificate) | git::https://github.com/leanspace/terraform-aws-modules.git//acm | v0.1.2 |
| <a name="module_bucket"></a> [bucket](#module\_bucket) | git::https://github.com/leanspace/terraform-aws-modules.git//s3/bucket | v0.1.2 |
| <a name="module_cluster_autoscaler_irsa_role"></a> [cluster\_autoscaler\_irsa\_role](#module\_cluster\_autoscaler\_irsa\_role) | git::https://github.com/leanspace/terraform-aws-modules.git//iam/irsa-role | v0.1.2 |
| <a name="module_db_kms_key"></a> [db\_kms\_key](#module\_db\_kms\_key) | git::https://github.com/leanspace/terraform-aws-modules.git//kms | v0.1.2 |
| <a name="module_eks_cluster"></a> [eks\_cluster](#module\_eks\_cluster) | git::https://github.com/leanspace/terraform-aws-modules.git//eks/cluster | v0.1.2 |
| <a name="module_eks_control_plane_logs"></a> [eks\_control\_plane\_logs](#module\_eks\_control\_plane\_logs) | git::https://github.com/leanspace/terraform-aws-modules.git//eks/logs | v0.1.2 |
| <a name="module_eks_managed_node_group"></a> [eks\_managed\_node\_group](#module\_eks\_managed\_node\_group) | git::https://github.com/leanspace/terraform-aws-modules.git//eks/node-group | v0.1.2 |
| <a name="module_install_coredns_addon"></a> [install\_coredns\_addon](#module\_install\_coredns\_addon) | git::https://github.com/leanspace/terraform-aws-modules.git//eks/addons | v0.1.2 |
| <a name="module_install_ebscsi_addon"></a> [install\_ebscsi\_addon](#module\_install\_ebscsi\_addon) | git::https://github.com/leanspace/terraform-aws-modules.git//eks/addons | v0.1.2 |
| <a name="module_opensearch"></a> [opensearch](#module\_opensearch) | git::https://github.com/leanspace/terraform-aws-modules.git//opensearch | v0.1.2 |
| <a name="module_opensearch_kms_key"></a> [opensearch\_kms\_key](#module\_opensearch\_kms\_key) | git::https://github.com/leanspace/terraform-aws-modules.git//kms | v0.1.2 |
| <a name="module_postgres"></a> [postgres](#module\_postgres) | git::https://github.com/leanspace/terraform-aws-modules.git//database | v0.1.2 |
| <a name="module_s3_for_sqs_bucket"></a> [s3\_for\_sqs\_bucket](#module\_s3\_for\_sqs\_bucket) | git::https://github.com/leanspace/terraform-aws-modules.git//s3/bucket | v0.1.2 |
| <a name="module_s3_kafka_bridge_irsa_role"></a> [s3\_kafka\_bridge\_irsa\_role](#module\_s3\_kafka\_bridge\_irsa\_role) | git::https://github.com/leanspace/terraform-aws-modules.git//iam/irsa-role | v0.1.2 |
| <a name="module_services_s3_irsa_role"></a> [services\_s3\_irsa\_role](#module\_services\_s3\_irsa\_role) | git::https://github.com/leanspace/terraform-aws-modules.git//iam/irsa-role | v0.1.2 |
| <a name="module_vault_export_acm"></a> [vault\_export\_acm](#module\_vault\_export\_acm) | git::https://github.com/leanspace/platform-infra-modules.git//vault | main |
| <a name="module_vault_export_database"></a> [vault\_export\_database](#module\_vault\_export\_database) | git::https://github.com/leanspace/platform-infra-modules.git//vault | main |
| <a name="module_vault_export_eks"></a> [vault\_export\_eks](#module\_vault\_export\_eks) | git::https://github.com/leanspace/platform-infra-modules.git//vault | main |
| <a name="module_vault_export_networking"></a> [vault\_export\_networking](#module\_vault\_export\_networking) | git::https://github.com/leanspace/platform-infra-modules.git//vault | main |
| <a name="module_vault_export_opensearch"></a> [vault\_export\_opensearch](#module\_vault\_export\_opensearch) | git::https://github.com/leanspace/platform-infra-modules.git//vault | main |
| <a name="module_vault_export_s3"></a> [vault\_export\_s3](#module\_vault\_export\_s3) | git::https://github.com/leanspace/platform-infra-modules.git//vault | main |
| <a name="module_vault_export_s3_kafka_bridge"></a> [vault\_export\_s3\_kafka\_bridge](#module\_vault\_export\_s3\_kafka\_bridge) | git::https://github.com/leanspace/platform-infra-modules.git//vault | main |
| <a name="module_vpc"></a> [vpc](#module\_vpc) | git::https://github.com/leanspace/terraform-aws-modules.git//networking/vpc | v0.1.2 |
| <a name="module_vpc_endpoints"></a> [vpc\_endpoints](#module\_vpc\_endpoints) | git::https://github.com/leanspace/terraform-aws-modules.git//networking/vpc-endpoints | v0.1.2 |
| <a name="module_vpc_flow_logs"></a> [vpc\_flow\_logs](#module\_vpc\_flow\_logs) | git::https://github.com/leanspace/terraform-aws-modules.git//networking/vpc-flow-logs | v0.1.2 |
| <a name="module_vpc_lattice"></a> [vpc\_lattice](#module\_vpc\_lattice) | git::https://github.com/leanspace/terraform-aws-modules.git//networking/vpc-lattice | v0.1.2 |

## Resources

| Name | Type |
| ---- | ---- |
| [aws_ec2_tag.private_subnet_cluster](https://registry.terraform.io/providers/hashicorp/aws/5.95.0/docs/resources/ec2_tag) | resource |
| [aws_ec2_tag.private_subnet_internal_elb](https://registry.terraform.io/providers/hashicorp/aws/5.95.0/docs/resources/ec2_tag) | resource |
| [aws_ec2_tag.public_subnet_cluster](https://registry.terraform.io/providers/hashicorp/aws/5.95.0/docs/resources/ec2_tag) | resource |
| [aws_ec2_tag.public_subnet_elb](https://registry.terraform.io/providers/hashicorp/aws/5.95.0/docs/resources/ec2_tag) | resource |
| [aws_eks_access_entry.admins](https://registry.terraform.io/providers/hashicorp/aws/5.95.0/docs/resources/eks_access_entry) | resource |
| [aws_eks_access_entry.github_eks_deploy](https://registry.terraform.io/providers/hashicorp/aws/5.95.0/docs/resources/eks_access_entry) | resource |
| [aws_eks_access_policy_association.admins](https://registry.terraform.io/providers/hashicorp/aws/5.95.0/docs/resources/eks_access_policy_association) | resource |
| [aws_eks_access_policy_association.github_eks_deploy](https://registry.terraform.io/providers/hashicorp/aws/5.95.0/docs/resources/eks_access_policy_association) | resource |
| [aws_iam_openid_connect_provider.github](https://registry.terraform.io/providers/hashicorp/aws/5.95.0/docs/resources/iam_openid_connect_provider) | resource |
| [aws_iam_policy.agent_s3_for_sqs](https://registry.terraform.io/providers/hashicorp/aws/5.95.0/docs/resources/iam_policy) | resource |
| [aws_iam_policy.alb_controller](https://registry.terraform.io/providers/hashicorp/aws/5.95.0/docs/resources/iam_policy) | resource |
| [aws_iam_role.alb_controller](https://registry.terraform.io/providers/hashicorp/aws/5.95.0/docs/resources/iam_role) | resource |
| [aws_iam_role.ebs_csi](https://registry.terraform.io/providers/hashicorp/aws/5.95.0/docs/resources/iam_role) | resource |
| [aws_iam_role.github_deployment](https://registry.terraform.io/providers/hashicorp/aws/5.95.0/docs/resources/iam_role) | resource |
| [aws_iam_role.github_eks_deploy](https://registry.terraform.io/providers/hashicorp/aws/5.95.0/docs/resources/iam_role) | resource |
| [aws_iam_role_policy.github_eks_deploy](https://registry.terraform.io/providers/hashicorp/aws/5.95.0/docs/resources/iam_role_policy) | resource |
| [aws_iam_role_policy_attachment.agent_s3_for_sqs](https://registry.terraform.io/providers/hashicorp/aws/5.95.0/docs/resources/iam_role_policy_attachment) | resource |
| [aws_iam_role_policy_attachment.alb_controller_attach](https://registry.terraform.io/providers/hashicorp/aws/5.95.0/docs/resources/iam_role_policy_attachment) | resource |
| [aws_iam_role_policy_attachment.ebs_csi](https://registry.terraform.io/providers/hashicorp/aws/5.95.0/docs/resources/iam_role_policy_attachment) | resource |
| [aws_iam_role_policy_attachment.github_deployment_admin](https://registry.terraform.io/providers/hashicorp/aws/5.95.0/docs/resources/iam_role_policy_attachment) | resource |
| [aws_s3_bucket_notification.s3_kafka_bridge](https://registry.terraform.io/providers/hashicorp/aws/5.95.0/docs/resources/s3_bucket_notification) | resource |
| [aws_security_group.vpc_lattice_allow_all](https://registry.terraform.io/providers/hashicorp/aws/5.95.0/docs/resources/security_group) | resource |
| [aws_security_group_rule.postgres_self_reference](https://registry.terraform.io/providers/hashicorp/aws/5.95.0/docs/resources/security_group_rule) | resource |
| [aws_sqs_queue.s3_kafka_bridge](https://registry.terraform.io/providers/hashicorp/aws/5.95.0/docs/resources/sqs_queue) | resource |
| [aws_sqs_queue.s3_kafka_bridge_dlq](https://registry.terraform.io/providers/hashicorp/aws/5.95.0/docs/resources/sqs_queue) | resource |
| [aws_sqs_queue_policy.s3_kafka_bridge](https://registry.terraform.io/providers/hashicorp/aws/5.95.0/docs/resources/sqs_queue_policy) | resource |
| [time_sleep.wait_for_oidc](https://registry.terraform.io/providers/hashicorp/time/0.13.1/docs/resources/sleep) | resource |
| [aws_availability_zones.available](https://registry.terraform.io/providers/hashicorp/aws/5.95.0/docs/data-sources/availability_zones) | data source |
| [aws_caller_identity.current](https://registry.terraform.io/providers/hashicorp/aws/5.95.0/docs/data-sources/caller_identity) | data source |
| [aws_eks_cluster.this](https://registry.terraform.io/providers/hashicorp/aws/5.95.0/docs/data-sources/eks_cluster) | data source |
| [aws_iam_openid_connect_provider.oidc](https://registry.terraform.io/providers/hashicorp/aws/5.95.0/docs/data-sources/iam_openid_connect_provider) | data source |
| [aws_iam_session_context.current](https://registry.terraform.io/providers/hashicorp/aws/5.95.0/docs/data-sources/iam_session_context) | data source |
| [aws_partition.current](https://registry.terraform.io/providers/hashicorp/aws/5.95.0/docs/data-sources/partition) | data source |
| [aws_region.current](https://registry.terraform.io/providers/hashicorp/aws/5.95.0/docs/data-sources/region) | data source |
| [aws_route53_zone.selected](https://registry.terraform.io/providers/hashicorp/aws/5.95.0/docs/data-sources/route53_zone) | data source |
| [aws_s3_bucket.s3_kafka_bridge](https://registry.terraform.io/providers/hashicorp/aws/5.95.0/docs/data-sources/s3_bucket) | data source |
| [aws_secretsmanager_secret_version.db_master_password](https://registry.terraform.io/providers/hashicorp/aws/5.95.0/docs/data-sources/secretsmanager_secret_version) | data source |
| [http_http.alb_controller_policy](https://registry.terraform.io/providers/hashicorp/http/3.4.5/docs/data-sources/http) | data source |

## Inputs

| Name | Description | Type | Default | Required |
| ---- | ----------- | ---- | ------- | :------: |
| <a name="input_alternative_names"></a> [alternative\_names](#input\_alternative\_names) | List of alternative domain names for the certificate | `list(string)` | `[]` | no |
| <a name="input_aurora_engine_version"></a> [aurora\_engine\_version](#input\_aurora\_engine\_version) | Aurora PostgreSQL engine version | `string` | `"14.13"` | no |
| <a name="input_aurora_instances"></a> [aurora\_instances](#input\_aurora\_instances) | Map of Aurora instances | `map(any)` | <pre>{<br/>  "1": {<br/>    "auto_minor_version_upgrade": false,<br/>    "ca_cert_identifier": "rds-ca-ecc384-g1",<br/>    "db_parameter_group_name": "default.aurora-postgresql14",<br/>    "instance_class": "db.t3.medium",<br/>    "performance_insights_enabled": true,<br/>    "publicly_accessible": false<br/>  }<br/>}</pre> | no |
| <a name="input_aws_region"></a> [aws\_region](#input\_aws\_region) | The AWS region to deploy resources in | `string` | n/a | yes |
| <a name="input_azs"></a> [azs](#input\_azs) | A list of availability zones names or ids in the region | `list(string)` | `[]` | no |
| <a name="input_cluster_version"></a> [cluster\_version](#input\_cluster\_version) | EKS cluster version | `string` | `"1.32"` | no |
| <a name="input_component_category"></a> [component\_category](#input\_component\_category) | The category of the component being deployed | `string` | `"platform-infrastructure"` | no |
| <a name="input_component_name"></a> [component\_name](#input\_component\_name) | Name of the component being deployed (local-backend only) | `string` | `"null"` | no |
| <a name="input_coredns_addon_version"></a> [coredns\_addon\_version](#input\_coredns\_addon\_version) | CoreDNS addon version | `string` | `"v1.11.4-eksbuild.2"` | no |
| <a name="input_data_node_count"></a> [data\_node\_count](#input\_data\_node\_count) | Number of data nodes (Only applicable if mode is CUSTOM) | `number` | `null` | no |
| <a name="input_data_node_type"></a> [data\_node\_type](#input\_data\_node\_type) | Instance type for data nodes (Only applicable if mode is CUSTOM) | `string` | `null` | no |
| <a name="input_database_deletion_protection"></a> [database\_deletion\_protection](#input\_database\_deletion\_protection) | RDS deletion protection on the Aurora cluster. Defaults to true (the underlying module's own safe default) - set to false only for throwaway test environments. A real apply blocked on "Cannot delete protected Cluster" during a terraform destroy means this needs to be false there, or deletion protection needs disabling directly via the AWS CLI/console first. | `bool` | `true` | no |
| <a name="input_deployment_mode"></a> [deployment\_mode](#input\_deployment\_mode) | The mode of deployment for the OpenSearch cluster (PROD, DEV, or CUSTOM). Irrelevant (leave as default) when enable\_opensearch is false. | `string` | `"DEV"` | no |
| <a name="input_domain_name"></a> [domain\_name](#input\_domain\_name) | Domain name for the certificate. Required when enable\_acm is true; irrelevant (leave as default) otherwise. | `string` | `""` | no |
| <a name="input_ebs_addon_version"></a> [ebs\_addon\_version](#input\_ebs\_addon\_version) | ebs addon version | `string` | `"v1.43.0-eksbuild.1"` | no |
| <a name="input_eks_admin_principal_arns"></a> [eks\_admin\_principal\_arns](#input\_eks\_admin\_principal\_arns) | Extra IAM principal ARNs granted AmazonEKSClusterAdminPolicy. github-deployment-role is always included from the account ID (no iam:GetRole). SSO admin roles are not auto-discovered. | `list(string)` | `[]` | no |
| <a name="input_eks_pod_identity_agent_addon_version"></a> [eks\_pod\_identity\_agent\_addon\_version](#input\_eks\_pod\_identity\_agent\_addon\_version) | EKS Pod Identity Agent addon version | `string` | n/a | yes |
| <a name="input_enable_acm"></a> [enable\_acm](#input\_enable\_acm) | Whether to create the ACM certificate. | `bool` | `true` | no |
| <a name="input_enable_database"></a> [enable\_database](#input\_enable\_database) | Whether to create the Aurora Postgres database. | `bool` | `true` | no |
| <a name="input_enable_flow_log"></a> [enable\_flow\_log](#input\_enable\_flow\_log) | Whether or not to enable VPC Flow Logs | `bool` | `true` | no |
| <a name="input_enable_github_deployment_role"></a> [enable\_github\_deployment\_role](#input\_enable\_github\_deployment\_role) | Whether to create github-deployment-role: account-wide AdministratorAccess via GitHub Actions OIDC, restricted to github\_deployment\_role\_subjects (required when true - see its own validation). This role (and the GitHub OIDC provider it and github-eks-deploy both share) previously came from this account's own bootstrap process outside this repo - not present in a freshly-created account until created here. Defaults to false, same as enable\_github\_eks\_deploy\_role, since every existing environment's tfvars predates this variable and doesn't set github\_deployment\_role\_subjects. | `bool` | `false` | no |
| <a name="input_enable_github_deployment_role_admin_access"></a> [enable\_github\_deployment\_role\_admin\_access](#input\_enable\_github\_deployment\_role\_admin\_access) | Whether to grant `arn:aws:iam::<account_id>:role/github-deployment-role` EKS cluster-admin access. That role comes from this account's own bootstrap process (outside this repo) and may not exist in a freshly-created account - set to false there instead of letting the access entry fail on a nonexistent principal. | `bool` | `true` | no |
| <a name="input_enable_github_eks_deploy_role"></a> [enable\_github\_eks\_deploy\_role](#input\_enable\_github\_eks\_deploy\_role) | Create the `leanspace-<env>-github-eks-deploy` role (GitHub Actions OIDC, eks:DescribeCluster + cluster admin) used by platform-delivery's deploy-to-dev.yml. | `bool` | `false` | no |
| <a name="input_enable_networking"></a> [enable\_networking](#input\_enable\_networking) | Whether to create the networking module's VPC. Set to false (and provide vpc\_id/private\_subnets/public\_subnets) when reusing an existing VPC instead - e.g. during the agnostic migration, where the VPC already exists from a CloudFormation stack and this module's own state has nothing in it. | `bool` | `true` | no |
| <a name="input_enable_opensearch"></a> [enable\_opensearch](#input\_enable\_opensearch) | Whether to create the OpenSearch cluster. | `bool` | `true` | no |
| <a name="input_enable_vault_export"></a> [enable\_vault\_export](#input\_enable\_vault\_export) | Whether components export their important ARNs to Vault | `bool` | `true` | no |
| <a name="input_environment"></a> [environment](#input\_environment) | Environment for this deployment (e.g., agnostk, develop, prod) | `string` | n/a | yes |
| <a name="input_flow_log_destination_arn"></a> [flow\_log\_destination\_arn](#input\_flow\_log\_destination\_arn) | The ARN of the CloudWatch log group or S3 bucket where VPC Flow Logs will be pushed. If this ARN is a S3 bucket the appropriate permissions need to be set on that bucket's policy. When create\_flow\_log\_cloudwatch\_log\_group is set to false this argument must be provided | `string` | `""` | no |
| <a name="input_flow_log_destination_type"></a> [flow\_log\_destination\_type](#input\_flow\_log\_destination\_type) | Type of flow log destination. Can be s3, kinesis-data-firehose or cloud-watch-logs | `string` | `"s3"` | no |
| <a name="input_github_deployment_role_subjects"></a> [github\_deployment\_role\_subjects](#input\_github\_deployment\_role\_subjects) | GitHub OIDC sub patterns allowed to assume github-deployment-role, e.g. "repo:leanspace/platform-delivery:ref:refs/heads/main". Required when enable\_github\_deployment\_role is true. | `list(string)` | `[]` | no |
| <a name="input_github_eks_deploy_subjects"></a> [github\_eks\_deploy\_subjects](#input\_github\_eks\_deploy\_subjects) | GitHub OIDC sub patterns allowed to assume the github-eks-deploy role, e.g. "repo:leanspace/*:ref:refs/heads/main". Required when enable\_github\_eks\_deploy\_role is true. | `list(string)` | `[]` | no |
| <a name="input_high_availability"></a> [high\_availability](#input\_high\_availability) | Enable high availability for the OpenSearch cluster | `bool` | `false` | no |
| <a name="input_kms_key_id"></a> [kms\_key\_id](#input\_kms\_key\_id) | The ARN for the KMS encryption key. When specifying `kms_key_id`, `storage_encrypted` needs to be set to `true` | `string` | `null` | no |
| <a name="input_kube_proxy_addon_version"></a> [kube\_proxy\_addon\_version](#input\_kube\_proxy\_addon\_version) | Kube Proxy addon version | `string` | n/a | yes |
| <a name="input_master_node_type"></a> [master\_node\_type](#input\_master\_node\_type) | Instance type for master nodes (Only applicable if mode is CUSTOM) | `string` | `null` | no |
| <a name="input_name"></a> [name](#input\_name) | Name to be used on all the networking resources as identifier | `string` | `"leanspace-vpc"` | no |
| <a name="input_node_groups"></a> [node\_groups](#input\_node\_groups) | Map of EKS managed node groups to create. Keys are node group names. A 'system' pool is required (untainted add-ons + outputs asg\_name/min\_nodes/max\_nodes). | <pre>map(object({<br/>    minimum_node_count  = number<br/>    maximum_node_count  = number<br/>    desired_node_count  = number<br/>    node_instance_types = list(string)<br/>    node_capacity_type  = string<br/>    subnet_ids          = optional(list(string), [])<br/>    extra_labels        = optional(map(string), {})<br/>    taints = optional(list(object({<br/>      key    = string<br/>      value  = string<br/>      effect = string<br/>    })), [])<br/>    # Extra node role policies (key => ARN). null = module default (SSM + standard EKS worker/CNI/ECR).<br/>    iam_role_additional_policies = optional(map(string))<br/>  }))</pre> | n/a | yes |
| <a name="input_node_imds_hop_limit"></a> [node\_imds\_hop\_limit](#input\_node\_imds\_hop\_limit) | IMDSv2 hop limit on all node groups. 1 blocks pods from reaching the node role through IMDS; 2 is the current behaviour. Changing it rolls every node group | `number` | `2` | no |
| <a name="input_node_security_group_tags"></a> [node\_security\_group\_tags](#input\_node\_security\_group\_tags) | Extra node security group tags (null value removes a tag), passed to the cluster module. Use `{ "kubernetes.io/cluster/<cluster_name>" = null }` so the AWS Load Balancer Controller sees a single cluster-tagged SG per pod ENI. | `map(string)` | `{}` | no |
| <a name="input_opensearch_tls_security_policy"></a> [opensearch\_tls\_security\_policy](#input\_opensearch\_tls\_security\_policy) | TLS security policy for OpenSearch | `string` | `"Policy-Min-TLS-1-2-2019-07"` | no |
| <a name="input_opensearch_version"></a> [opensearch\_version](#input\_opensearch\_version) | Version of OpenSearch to deploy | `string` | `"OpenSearch_2.11"` | no |
| <a name="input_private_subnets"></a> [private\_subnets](#input\_private\_subnets) | Existing private subnet IDs for the EKS control plane and node groups. Required when vpc\_id is set. | `list(string)` | `[]` | no |
| <a name="input_profile"></a> [profile](#input\_profile) | The platform-delivery profile this environment belongs to (e.g. leanspace-aws) | `string` | n/a | yes |
| <a name="input_public_subnets"></a> [public\_subnets](#input\_public\_subnets) | Existing public subnet IDs to tag for internet-facing load balancers. Optional when vpc\_id is set. | `list(string)` | `[]` | no |
| <a name="input_resource_prefix"></a> [resource\_prefix](#input\_resource\_prefix) | The prefix for the resources | `string` | `"leanspace"` | no |
| <a name="input_retention_in_days"></a> [retention\_in\_days](#input\_retention\_in\_days) | Retention period for CloudWatch log groups in days | `number` | `90` | no |
| <a name="input_s3_buckets"></a> [s3\_buckets](#input\_s3\_buckets) | Map of S3 buckets to manage, keyed by a short logical name. Several keys<br/>are already known (the buckets the platform uses today, see<br/>local.known\_bucket\_names in s3.tf) and default to disabled; reusing one<br/>of those keys here overrides its fields (most commonly just<br/>`enabled = true`). Any other key creates a brand-new, ad-hoc bucket the<br/>same way. Every bucket, known or ad-hoc, defaults to disabled unless<br/>explicitly enabled.<br/><br/>versioning\_enabled is left unset (null) rather than defaulting here so<br/>that enabling a known bucket (e.g. `{ enabled = true }`) doesn't silently<br/>override that bucket's category-appropriate default from<br/>local.known\_bucket\_overrides in s3.tf -- set it explicitly to override<br/>that default either way. | <pre>map(object({<br/>    enabled            = optional(bool, false)<br/>    name               = optional(string)<br/>    versioning_enabled = optional(bool)<br/>    force_destroy      = optional(bool, false)<br/>    sse_algorithm      = optional(string, "aws:kms")<br/>    kms_key_arn        = optional(string)<br/>    lifecycle_rule     = optional(any, [])<br/>    policy_json        = optional(string)<br/>    tags               = optional(map(string), {})<br/>  }))</pre> | `{}` | no |
| <a name="input_s3_for_sqs_tenant_keys"></a> [s3\_for\_sqs\_tenant\_keys](#input\_s3\_for\_sqs\_tenant\_keys) | Tenants to create an `<environment>-<tenant>-s3-for-sqs` bucket for; each needs an existing `<tenant>-agent-aws-credentials-role`. | `list(string)` | `[]` | no |
| <a name="input_s3_kafka_bridge_service_account"></a> [s3\_kafka\_bridge\_service\_account](#input\_s3\_kafka\_bridge\_service\_account) | IRSA subject of the in-cluster forwarder that moves bridged S3 events from SQS to Kafka. | `string` | `"system:serviceaccount:infra:s3-kafka-bridge"` | no |
| <a name="input_s3_kafka_bridges"></a> [s3\_kafka\_bridges](#input\_s3\_kafka\_bridges) | Bucket notifications to bridge into Kafka, keyed by the SQS queue suffix (`leanspace-<env>-<key>`). | <pre>map(object({<br/>    bucket        = string<br/>    events        = list(string)<br/>    filter_prefix = optional(string)<br/>    filter_suffix = optional(string)<br/>  }))</pre> | `{}` | no |
| <a name="input_services_s3_bucket_names"></a> [services\_s3\_bucket\_names](#input\_services\_s3\_bucket\_names) | S3 bucket names the services/lambda IRSA role (`leanspace-<env>-services-s3-access`)<br/>is granted read/write on. Bucket names differ per environment/AWS account (e.g.<br/>buckets reused from an existing ECS environment during a migration), so this must<br/>be set explicitly per environment - there is no sensible shared default. Leave as<br/>the default empty list to skip creating the role entirely (e.g. environments that<br/>don't need it yet, or where S3 access is still handled another way). | `list(string)` | `[]` | no |
| <a name="input_tags"></a> [tags](#input\_tags) | A map of tags to add to all resources | `map(string)` | `{}` | no |
| <a name="input_team_name"></a> [team\_name](#input\_team\_name) | Team name tag applied to component resources | `string` | `"devops"` | no |
| <a name="input_tfstate_path"></a> [tfstate\_path](#input\_tfstate\_path) | Path to the local backend terraform state file (local-backend only) | `string` | `"null"` | no |
| <a name="input_vault_customer"></a> [vault\_customer](#input\_vault\_customer) | Customer path segment for Vault exports; required when exports are enabled. | `string` | `""` | no |
| <a name="input_vault_provider"></a> [vault\_provider](#input\_vault\_provider) | Provider path segment for Vault exports, independent of profile. | `string` | `"aws"` | no |
| <a name="input_via_service"></a> [via\_service](#input\_via\_service) | AWS service that is using the KMS key (e.g., 'rds') | `string` | `"rds"` | no |
| <a name="input_vpc_cni_addon_version"></a> [vpc\_cni\_addon\_version](#input\_vpc\_cni\_addon\_version) | VPC CNI addon version | `string` | n/a | yes |
| <a name="input_vpc_id"></a> [vpc\_id](#input\_vpc\_id) | Existing VPC ID to deploy the EKS cluster into. When set, the networking module's VPC is not used. | `string` | `""` | no |

## Outputs

| Name | Description |
| ---- | ----------- |
| <a name="output_alb_controller_role_arn"></a> [alb\_controller\_role\_arn](#output\_alb\_controller\_role\_arn) | IRSA role ARN for the AWS Load Balancer Controller. |
| <a name="output_asg_name"></a> [asg\_name](#output\_asg\_name) | Autoscaling group name for the untainted system node group (cluster-autoscaler). |
| <a name="output_asg_names"></a> [asg\_names](#output\_asg\_names) | n/a |
| <a name="output_aurora_db_cluster_identifier"></a> [aurora\_db\_cluster\_identifier](#output\_aurora\_db\_cluster\_identifier) | The identifier of the Aurora DB cluster (null if enable\_database is false). |
| <a name="output_aurora_db_endpoint"></a> [aurora\_db\_endpoint](#output\_aurora\_db\_endpoint) | The endpoint of the Aurora DB cluster (null if enable\_database is false). |
| <a name="output_aurora_db_port"></a> [aurora\_db\_port](#output\_aurora\_db\_port) | The port of the Aurora DB cluster (null if enable\_database is false). |
| <a name="output_bucket_arns"></a> [bucket\_arns](#output\_bucket\_arns) | Map of logical bucket name to its ARN, for every enabled bucket |
| <a name="output_bucket_names"></a> [bucket\_names](#output\_bucket\_names) | Map of logical bucket name to its actual S3 bucket name, for every enabled bucket |
| <a name="output_certificate_arn"></a> [certificate\_arn](#output\_certificate\_arn) | ARN of the certificate for agnostk.leanspace.io (null if enable\_acm is false) |
| <a name="output_cluster_ca_certificate"></a> [cluster\_ca\_certificate](#output\_cluster\_ca\_certificate) | n/a |
| <a name="output_cluster_endpoint"></a> [cluster\_endpoint](#output\_cluster\_endpoint) | n/a |
| <a name="output_cluster_name"></a> [cluster\_name](#output\_cluster\_name) | n/a |
| <a name="output_database_cluster_arn"></a> [database\_cluster\_arn](#output\_database\_cluster\_arn) | The ARN of the Aurora DB cluster (null if enable\_database is false). |
| <a name="output_eks_cluster_arn"></a> [eks\_cluster\_arn](#output\_eks\_cluster\_arn) | The ARN of the EKS cluster. |
| <a name="output_flow_log_destination_arn"></a> [flow\_log\_destination\_arn](#output\_flow\_log\_destination\_arn) | The ARN of the VPC flow log destination (null if enable\_networking is false - no equivalent when reusing an existing VPC) |
| <a name="output_igw_arn"></a> [igw\_arn](#output\_igw\_arn) | The ARN of the Internet Gateway (null if enable\_networking is false - no equivalent when reusing an existing VPC) |
| <a name="output_igw_id"></a> [igw\_id](#output\_igw\_id) | The ID of the Internet Gateway (null if enable\_networking is false - no equivalent when reusing an existing VPC) |
| <a name="output_key_aliases"></a> [key\_aliases](#output\_key\_aliases) | List of aliases created for the KMS key (null if enable\_database is false). |
| <a name="output_key_arn"></a> [key\_arn](#output\_key\_arn) | The Amazon Resource Name (ARN) of the KMS key (null if enable\_database is false). |
| <a name="output_key_id"></a> [key\_id](#output\_key\_id) | The globally unique identifier for the KMS key (null if enable\_database is false). |
| <a name="output_max_nodes"></a> [max\_nodes](#output\_max\_nodes) | n/a |
| <a name="output_min_nodes"></a> [min\_nodes](#output\_min\_nodes) | n/a |
| <a name="output_nat_ids"></a> [nat\_ids](#output\_nat\_ids) | List of allocation ID of Elastic IPs created for AWS NAT Gateway (null if enable\_networking is false - no equivalent when reusing an existing VPC) |
| <a name="output_natgw_ids"></a> [natgw\_ids](#output\_natgw\_ids) | List of NAT Gateway IDs (null if enable\_networking is false - no equivalent when reusing an existing VPC) |
| <a name="output_node_security_group_id"></a> [node\_security\_group\_id](#output\_node\_security\_group\_id) | n/a |
| <a name="output_opensearch_arn"></a> [opensearch\_arn](#output\_opensearch\_arn) | ARN of the OpenSearch cluster (null if enable\_opensearch is false) |
| <a name="output_opensearch_endpoint"></a> [opensearch\_endpoint](#output\_opensearch\_endpoint) | Endpoint of the OpenSearch cluster (null if enable\_opensearch is false) |
| <a name="output_opensearch_name"></a> [opensearch\_name](#output\_opensearch\_name) | Name of the OpenSearch cluster (null if enable\_opensearch is false) |
| <a name="output_private_route_table_ids"></a> [private\_route\_table\_ids](#output\_private\_route\_table\_ids) | The ID of the VPC (null if enable\_networking is false - no equivalent when reusing an existing VPC) |
| <a name="output_private_subnet_arns"></a> [private\_subnet\_arns](#output\_private\_subnet\_arns) | List of ARNs of private subnets (null if enable\_networking is false - no equivalent when reusing an existing VPC) |
| <a name="output_private_subnets"></a> [private\_subnets](#output\_private\_subnets) | List of IDs of private subnets - either the ones this root created, or the existing ones passed in via var.private\_subnets when enable\_networking is false. |
| <a name="output_private_subnets_cidr_blocks"></a> [private\_subnets\_cidr\_blocks](#output\_private\_subnets\_cidr\_blocks) | List of cidr\_blocks of private subnets (null if enable\_networking is false - no equivalent when reusing an existing VPC) |
| <a name="output_public_route_table_ids"></a> [public\_route\_table\_ids](#output\_public\_route\_table\_ids) | The ID of the VPC (null if enable\_networking is false - no equivalent when reusing an existing VPC) |
| <a name="output_public_subnet_arns"></a> [public\_subnet\_arns](#output\_public\_subnet\_arns) | List of ARNs of public subnets (null if enable\_networking is false - no equivalent when reusing an existing VPC) |
| <a name="output_public_subnets"></a> [public\_subnets](#output\_public\_subnets) | List of IDs of public subnets (falls back to var.public\_subnets when enable\_networking is false) |
| <a name="output_public_subnets_cidr_blocks"></a> [public\_subnets\_cidr\_blocks](#output\_public\_subnets\_cidr\_blocks) | List of CIDR blocks of public subnets (null if enable\_networking is false - no equivalent when reusing an existing VPC) |
| <a name="output_s3_kafka_bridge_irsa_role_arn"></a> [s3\_kafka\_bridge\_irsa\_role\_arn](#output\_s3\_kafka\_bridge\_irsa\_role\_arn) | IRSA role ARN for the S3 -> Kafka forwarder (null if s3\_kafka\_bridges is empty). |
| <a name="output_s3_kafka_bridge_queue_urls"></a> [s3\_kafka\_bridge\_queue\_urls](#output\_s3\_kafka\_bridge\_queue\_urls) | SQS queue URL per bridged S3 notification (for the platform-delivery forwarder). |
| <a name="output_security_group_id"></a> [security\_group\_id](#output\_security\_group\_id) | The security group ID of the Aurora DB (null if enable\_database is false). |
| <a name="output_services_s3_irsa_role_arn"></a> [services\_s3\_irsa\_role\_arn](#output\_services\_s3\_irsa\_role\_arn) | IRSA role ARN for services/lambda S3 access (null if services\_s3\_bucket\_names is empty). |
| <a name="output_vpc_arn"></a> [vpc\_arn](#output\_vpc\_arn) | The ARN of the VPC (null if enable\_networking is false - no equivalent when reusing an existing VPC) |
| <a name="output_vpc_cidr_block"></a> [vpc\_cidr\_block](#output\_vpc\_cidr\_block) | n/a |
| <a name="output_vpc_flow_log_id"></a> [vpc\_flow\_log\_id](#output\_vpc\_flow\_log\_id) | The ID of the Flow Log resource (null if enable\_networking is false - no equivalent when reusing an existing VPC) |
| <a name="output_vpc_id"></a> [vpc\_id](#output\_vpc\_id) | The ID of the VPC - either the one this root created, or the existing one passed in via var.vpc\_id when enable\_networking is false. |
| <a name="output_vpc_name"></a> [vpc\_name](#output\_vpc\_name) | The name of the VPC specified as argument to this module |
<!-- END_TF_DOCS -->

## License

[MIT](LICENSE)
