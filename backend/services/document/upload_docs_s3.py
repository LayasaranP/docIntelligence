from core.logging_config import doc_intelligence_logger
import boto3
from botocore.exceptions import ClientError, NoCredentialsError
import os
from dotenv import load_dotenv

load_dotenv()


def upload_file_to_s3(file_obj, object_name):

    s3_client = boto3.client(
        's3',
        aws_access_key_id=os.getenv('AWS_ACCESS_KEY'),
        aws_secret_access_key=os.getenv('AWS_SECRET_KEY'),
        region_name=os.getenv('AWS_REGION')
    )

    try:
        # doc_intelligence_logger.info("Uploading %s to bucket %s as %s",
        #             file_obj, object_name)
        
        s3_client.upload_fileobj(file_obj, os.getenv('AWS_S3_BUCKET'), object_name)
        # doc_intelligence_logger.info("Upload successful.")

        return True
    
    except FileNotFoundError:
        return "File not found"
        # doc_intelligence_logger.error("The file was not found")

    except NoCredentialsError:
        return "AWS credentials not available"
        # doc_intelligence_logger.error("AWS credentials not available")

    except ClientError as e:
        return f"Client error: {e}"
        # doc_intelligence_logger.exception(f"Upload failed: {e}")

    except Exception as e:
        return f"An unexpected error occurred: {e}"
        # doc_intelligence_logger.exception(f"An unexpected error occurred: {e}")

    return False
