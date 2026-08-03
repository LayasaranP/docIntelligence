from core.config import file_metadata, user_collection
from bson import ObjectId
from time import gmtime, strftime
import time

def update_file_info(file_name: str, file_size: int, user_id: str, presigend_url: str):
    try:
        if not file_name:
            return "file name is must"
        if not file_size:
            return "file size is must"
        if not user_id:
            return "user id is must"
        
        check_user_exists = user_collection.find_one({
            "_id": ObjectId(user_id)
        })

        if check_user_exists is None:
            return "user does not exists"
        
        file_metadata.insert_one({
            "user_id": user_id,
            "presigned_url": presigend_url,
            "file_name": file_name,
            "file_size": file_size,
            "status": "Uplaoding",
            "upload_date": strftime("%b %d, %H:%M:%S",  gmtime(time.time()))
        })

        return "Uploaded sucessfully"

    except Exception as e:
        return f"unexpected error occured: {e}"
    

def get_file_info(user_id: str, skip: int, limit: int):
    try:
        if not user_id:
            return "user id is must"
        
        check_user_exists = user_collection.find({
            "user_id": user_id
        }).skip(skip).limit(limit)

        if check_user_exists is None:
            return "user does not exists"
        
        file_data = []
        for data in check_user_exists:
            file_data.append({
                "user_id": data["user_id"],
                "file_name": data["file_name"],
                "file_size": data["file_size"],
                "upload_date": data["upload_data"]
            })

        return file_data

    except Exception as e:
        return f"unexpected error occured: {e}"