import json
import os
import pathlib
import re
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


class VaultKeyValidation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        source = (ROOT / 'variables.tf').read_text()
        cls.directory = tempfile.TemporaryDirectory()
        cls.workdir = pathlib.Path(cls.directory.name)
        blocks = []
        for name in ('s3_buckets', 's3_kafka_bridges'):
            match = re.search(r'^variable "' + name + r'" \{\n.*?^\}', source, re.M | re.S)
            if not match:
                raise AssertionError(f'missing variable {name}')
            blocks.append(match.group())
        prefix_match = re.search(r'^\s*vault_export_prefix\s*=\s*("[^\n]+")',
                                 (ROOT / 'common.tf').read_text(), re.M)
        if not prefix_match:
            raise AssertionError('missing Vault export prefix')
        prefix = prefix_match.group(1)
        paths = []
        for filename in ('s3.tf', 's3-kafka-bridge.tf'):
            match = re.search(r'^\s*path\s*=\s*("\$\{local\.vault_export_prefix\}/[^\n"]*\$\{k\}[^\n"]*")',
                              (ROOT / filename).read_text(), re.M)
            if not match:
                raise AssertionError(f'missing export path in {filename}')
            paths.append(match.group(1))
        (cls.workdir / 'main.tf').write_text('\n\n'.join(blocks) + f'''
variable "vault_customer" {{ default = "customer" }}
variable "vault_provider" {{ default = "aws" }}
variable "environment" {{ default = "dev" }}
locals {{ vault_export_prefix = {prefix} }}
output "paths" {{
  value = concat(
    [for k in keys(var.s3_buckets) : {paths[0]}],
    [for k in keys(var.s3_kafka_bridges) : {paths[1]}]
  )
}}
''')
        cls.run_terraform('init', '-backend=false', '-input=false')

    @classmethod
    def tearDownClass(cls):
        cls.directory.cleanup()

    @classmethod
    def run_terraform(cls, *args):
        env = os.environ.copy()
        env.update({'TF_IN_AUTOMATION': '1', 'TF_INPUT': '0'})
        result = subprocess.run(['terraform', *args, '-no-color'], cwd=cls.workdir,
                                env=env, text=True, capture_output=True)
        if args[0] == 'init' and result.returncode:
            raise AssertionError(result.stdout + result.stderr)
        return result

    def plan(self, variable, key):
        value = {} if variable == 's3_buckets' else {'bucket': 'example', 'events': ['s3:ObjectCreated:*']}
        return self.run_terraform('plan', '-refresh=false', '-input=false',
                                  '-var=' + variable + '=' + json.dumps({key: value}))

    def test_invalid_keys_are_rejected(self):
        for variable in ('s3_buckets', 's3_kafka_bridges'):
            for key in ('', 'nested/key', '/leading', 'trailing/'):
                with self.subTest(variable=variable, key=key):
                    result = self.plan(variable, key)
                    self.assertNotEqual(result.returncode, 0, result.stdout)
                    self.assertIn('Invalid value for variable', result.stderr)
                    self.assertIn(variable, result.stderr)

    def test_valid_keys_produce_single_parameter_segments(self):
        for variable, expected in (
            ('s3_buckets', 'customer/aws/dev/s3_logs-chunks_arn'),
            ('s3_kafka_bridges', 'customer/aws/dev/s3_kafka_bridge_logs-chunks_queue_url'),
        ):
            with self.subTest(variable=variable):
                result = self.plan(variable, 'logs-chunks')
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(expected, result.stdout)


if __name__ == '__main__':
    unittest.main()
