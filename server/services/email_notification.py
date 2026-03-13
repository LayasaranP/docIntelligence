import boto3
import os
from botocore.exceptions import ClientError
from dotenv import load_dotenv

load_dotenv()

ses_client = boto3.client(
    'ses',
    aws_access_key_id=os.getenv("AWS_ACCESS_KEY"),
    aws_secret_access_key=os.getenv("AWS_SECRET_KEY"),
    region_name=os.getenv("AWS_REGION")
)

def send_email_notification(to_email, subject, body):
    try:
        response = ses_client.send_email(
            Source="pvlayasaran@gmail.com",
            Destination={
                'ToAddresses': [to_email]
            },
            Message={
                'Subject': {
                    'Data': subject
                },
                'Body': {
                    'Text': {
                        'Data': body
                    }
                }
            }
        )
        return f"Email sent! Message ID: {response['MessageId']}"
    except ClientError as e:
        return f"Failed to send email: {e.response['Error']['Message']}"
    except Exception as e:
        return f"An error occurred: {str(e)}"

def verify_email(to_email):
    try:
        verify_email = ses_client.verify_email_address(
            EmailAddress=to_email
        )

        status_code = verify_email.get("ResponseMetadata", {}).get("HTTPStatusCode")

        if status_code != 200:
            return f"Failed to verify email address {to_email}."
        
    except ClientError as e:
        return f"Failed to send verification email: {e.response['Error']['Message']}"
    except Exception as e:
        return f"An error occurred: {str(e)}"