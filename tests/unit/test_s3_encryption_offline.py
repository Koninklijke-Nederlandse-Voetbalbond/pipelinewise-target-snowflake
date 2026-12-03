"""Offline checks for the connector's internal encryption API and S3 adapter."""
import base64
import io
from pathlib import Path
from unittest.mock import Mock, patch

import pytest
from snowflake.connector.constants import EncryptionMetadata
from snowflake.connector.encryption_util import SnowflakeEncryptionUtil
from snowflake.connector.storage_client import SnowflakeFileEncryptionMaterial

from target_snowflake.upload_clients.s3_upload_client import S3UploadClient


@pytest.mark.parametrize('acl', [None, 'bucket-owner-full-control'])
def test_unencrypted_upload_offline(tmp_path: Path, acl: str | None) -> None:
    """Upload a local file through the mocked unencrypted path, with optional ACL."""
    source = tmp_path / 'batch.csv'
    source.write_bytes(b'local synthetic record\n')
    fake_s3 = Mock()
    with patch.object(S3UploadClient, '_create_s3_client', return_value=fake_s3):
        client = S3UploadClient({'s3_bucket': 'offline', 's3_acl': acl})
    key = client.upload_file(str(source), 'stream', temp_dir=str(tmp_path))
    fake_s3.upload_file.assert_called_once_with(
        str(source), 'offline', key, ExtraArgs={'ACL': acl} if acl else None)
    assert source.exists()


@pytest.mark.parametrize('fail_upload', [False, True])
def test_encrypted_upload_offline(tmp_path: Path, fail_upload: bool) -> None:
    """Encrypt and decrypt locally while mocking S3 success and failure."""
    master_key = base64.b64encode(b'a' * 32).decode('ascii')
    plaintext = b'local synthetic record\n'
    source = tmp_path / 'batch.csv'
    source.write_bytes(plaintext)
    uploaded = {}

    def fake_upload(filename: str, bucket: str, key: str, ExtraArgs: dict) -> None:
        """Capture the encrypted upload and optionally simulate an S3 failure."""
        uploaded.update(filename=filename, bucket=bucket, key=key, data=Path(filename).read_bytes(),
                        metadata=ExtraArgs['Metadata'])
        if fail_upload:
            raise RuntimeError('simulated upload failure')

    fake_s3 = Mock()
    fake_s3.upload_file.side_effect = fake_upload
    with patch.object(S3UploadClient, '_create_s3_client', return_value=fake_s3):
        client = S3UploadClient({'s3_bucket': 'offline', 'client_side_encryption_master_key': master_key})
    if fail_upload:
        with pytest.raises(RuntimeError, match='simulated upload failure'):
            client.upload_file(str(source), 'stream', temp_dir=str(tmp_path))
    else:
        key = client.upload_file(str(source), 'stream', temp_dir=str(tmp_path))
        assert key == uploaded['key']
    assert uploaded['bucket'] == 'offline'
    assert uploaded['data'] != plaintext
    assert not Path(uploaded['filename']).exists()
    material = SnowflakeFileEncryptionMaterial(master_key, '', 0)
    metadata = EncryptionMetadata(uploaded['metadata']['x-amz-key'], uploaded['metadata']['x-amz-iv'], '')
    output = io.BytesIO()
    SnowflakeEncryptionUtil.decrypt_stream(metadata, material, io.BytesIO(uploaded['data']), output)
    assert output.getvalue() == plaintext
