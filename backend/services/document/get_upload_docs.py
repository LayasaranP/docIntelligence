import boto3
import os
from botocore.exceptions import ClientError, NoCredentialsError
from dotenv import load_dotenv

load_dotenv()

def download_s3_file_locally(s3_key: str, local_path: str):
    s3_client = boto3.client(
        's3',
        aws_access_key_id=os.getenv('AWS_ACCESS_KEY'),
        aws_secret_access_key=os.getenv('AWS_SECRET_KEY'),
        region_name=os.getenv('AWS_REGION')
    )
    bucket_name = os.getenv('AWS_S3_BUCKET')

    try:
        # Ensure local directory exists
        os.makedirs(os.path.dirname(local_path), exist_ok=True)
        
        s3_client.download_file(bucket_name, s3_key, local_path)
        
        return {"success": True, "message": "Download successful", "path": local_path}

    except ClientError as e:
        error_code = e.response.get("Error", {}).get("Code")
        if error_code in ["404", "NoSuchKey"]:
            return {"success": False, "error": "File not found", "code": 404}
        elif error_code == "403":
            return {"success": False, "error": "Permission denied", "code": 403}
        return {"success": False, "error": f"S3 Client Error: {error_code}", "code": 500}
            
    except NoCredentialsError:
        return {"success": False, "error": "Invalid AWS Credentials", "code": 500}
        
    except OSError as e:
        return {"success": False, "error": f"File System Error: {str(e)}", "code": 500}
        
    except Exception as e:
        return {"success": False, "error": f"Unexpected error: {str(e)}", "code": 500}