import boto3
BUCKET_NAME = ''

s3:boto3 = boto3.client(
    "s3",
    region_name="",
    aws_access_key_id="",
    aws_secret_access_key="",
)

response = s3.head_bucket(
    Bucket=BUCKET_NAME
)

print("S3 bucket access successful!")
print(response)


s3.upload_file(
    "test.png",
    BUCKET_NAME,
    "test/test.png",
)

print("Upload successful!")