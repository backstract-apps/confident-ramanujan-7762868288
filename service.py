from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse
import models, schemas
import boto3
import jwt
from datetime import datetime
import requests
import math
import os
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request, db: Session
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    record_to_be_added = {
        "id": id,
        "role": role,
        "email": user_identity,
        "password": encrypt_pass,
        "created_at_dt": created_at_dt,
        "voter_id_number": voter_id_number,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    # db.refresh(new_users)
    post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """seQrQkY1XRiSojCz_SxyuSeiruPWj6ctGSDvKkbuIqE="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: Union[int, float] = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    voter_id_number: str = raw_data.voter_id_number
    role: str = raw_data.role
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "role": role,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
            "voter_id_number": voter_id_number,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        # db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def get_votes(request: Request, db: Session):

    query = db.query(models.Votes)

    votes_all = query.all()
    votes_all = (
        [new_data.to_dict() for new_data in votes_all] if votes_all else votes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"votes_all": votes_all},
    }
    return res


async def get_votes_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Votes)
    query = query.filter(and_(models.Votes.id == id))

    votes_one = query.first()

    votes_one = (
        (votes_one.to_dict() if hasattr(votes_one, "to_dict") else vars(votes_one))
        if votes_one
        else votes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"votes_one": votes_one},
    }
    return res


async def post_votes(
    request: Request,
    db: Session,
    raw_data: schemas.PostVotes,
):
    election_id: Union[int, float] = raw_data.election_id
    user_id: Union[int, float] = raw_data.user_id
    encrypted_candidate_ref: str = raw_data.encrypted_candidate_ref
    receipt_token: str = raw_data.receipt_token
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "election_id": election_id,
        "created_at_dt": created_at_dt,
        "receipt_token": receipt_token,
        "encrypted_candidate_ref": encrypted_candidate_ref,
    }
    new_votes = models.Votes(**record_to_be_added)
    db.add(new_votes)
    db.commit()
    # db.refresh(new_votes)
    votes_inserted_record = new_votes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"votes_inserted_record": votes_inserted_record},
    }
    return res


async def put_votes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutVotesId,
):
    id: Union[int, float] = raw_data.id
    election_id: Union[int, float] = raw_data.election_id
    user_id: Union[int, float] = raw_data.user_id
    encrypted_candidate_ref: str = raw_data.encrypted_candidate_ref
    receipt_token: str = raw_data.receipt_token
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Votes)
    query = query.filter(and_(models.Votes.id == id))
    votes_edited_record = query.first()

    if votes_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "election_id": election_id,
            "created_at_dt": created_at_dt,
            "receipt_token": receipt_token,
            "encrypted_candidate_ref": encrypted_candidate_ref,
        }.items():
            setattr(votes_edited_record, key, value)

        db.commit()

        # db.refresh(votes_edited_record)

        votes_edited_record = (
            votes_edited_record.to_dict()
            if hasattr(votes_edited_record, "to_dict")
            else vars(votes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"votes_edited_record": votes_edited_record},
    }
    return res


async def get_candidates(request: Request, db: Session):

    query = db.query(models.Candidates)

    candidates_all = query.all()
    candidates_all = (
        [new_data.to_dict() for new_data in candidates_all]
        if candidates_all
        else candidates_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"candidates_all": candidates_all},
    }
    return res


async def get_candidates_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Candidates)
    query = query.filter(and_(models.Candidates.id == id))

    candidates_one = query.first()

    candidates_one = (
        (
            candidates_one.to_dict()
            if hasattr(candidates_one, "to_dict")
            else vars(candidates_one)
        )
        if candidates_one
        else candidates_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"candidates_one": candidates_one},
    }
    return res


async def post_candidates(
    request: Request,
    db: Session,
    raw_data: schemas.PostCandidates,
):
    election_id: Union[int, float] = raw_data.election_id
    name: str = raw_data.name
    party: str = raw_data.party
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "party": party,
        "election_id": election_id,
        "created_at_dt": created_at_dt,
    }
    new_candidates = models.Candidates(**record_to_be_added)
    db.add(new_candidates)
    db.commit()
    # db.refresh(new_candidates)
    candidates_inserted_record = new_candidates.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"candidates_inserted_record": candidates_inserted_record},
    }
    return res


async def get_elections(request: Request, db: Session):

    query = db.query(models.Elections)

    elections_all = query.all()
    elections_all = (
        [new_data.to_dict() for new_data in elections_all]
        if elections_all
        else elections_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"elections_all": elections_all},
    }
    return res


async def get_elections_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Elections)
    query = query.filter(and_(models.Elections.id == id))

    elections_one = query.first()

    elections_one = (
        (
            elections_one.to_dict()
            if hasattr(elections_one, "to_dict")
            else vars(elections_one)
        )
        if elections_one
        else elections_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"elections_one": elections_one},
    }
    return res


async def post_elections(
    request: Request,
    db: Session,
    raw_data: schemas.PostElections,
):
    title: str = raw_data.title
    start_time_dt: str = convert_to_datetime(raw_data.start_time_dt)
    end_time_dt: str = convert_to_datetime(raw_data.end_time_dt)
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "title": title,
        "status": status,
        "end_time_dt": end_time_dt,
        "created_at_dt": created_at_dt,
        "start_time_dt": start_time_dt,
    }
    new_elections = models.Elections(**record_to_be_added)
    db.add(new_elections)
    db.commit()
    # db.refresh(new_elections)
    elections_inserted_record = new_elections.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"elections_inserted_record": elections_inserted_record},
    }
    return res


async def put_elections_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutElectionsId,
):
    id: Union[int, float] = raw_data.id
    title: str = raw_data.title
    start_time_dt: str = convert_to_datetime(raw_data.start_time_dt)
    end_time_dt: str = convert_to_datetime(raw_data.end_time_dt)
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Elections)
    query = query.filter(and_(models.Elections.id == id))
    elections_edited_record = query.first()

    if elections_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "status": status,
            "end_time_dt": end_time_dt,
            "created_at_dt": created_at_dt,
            "start_time_dt": start_time_dt,
        }.items():
            setattr(elections_edited_record, key, value)

        db.commit()

        # db.refresh(elections_edited_record)

        elections_edited_record = (
            elections_edited_record.to_dict()
            if hasattr(elections_edited_record, "to_dict")
            else vars(elections_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"elections_edited_record": elections_edited_record},
    }
    return res


async def delete_elections_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Elections)
    query = query.filter(and_(models.Elections.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        elections_deleted = record_to_delete.to_dict()
    else:
        elections_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"elections_deleted": elections_deleted},
    }
    return res


async def get_users(request: Request, db: Session):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    voter_id_number: str = raw_data.voter_id_number
    role: str = raw_data.role
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "role": role,
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
        "voter_id_number": voter_id_number,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    # db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def delete_users_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def put_candidates_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCandidatesId,
):
    id: Union[int, float] = raw_data.id
    election_id: Union[int, float] = raw_data.election_id
    name: str = raw_data.name
    party: str = raw_data.party
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Candidates)
    query = query.filter(and_(models.Candidates.id == id))
    candidates_edited_record = query.first()

    if candidates_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "party": party,
            "election_id": election_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(candidates_edited_record, key, value)

        db.commit()

        # db.refresh(candidates_edited_record)

        candidates_edited_record = (
            candidates_edited_record.to_dict()
            if hasattr(candidates_edited_record, "to_dict")
            else vars(candidates_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"candidates_edited_record": candidates_edited_record},
    }
    return res


async def delete_candidates_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Candidates)
    query = query.filter(and_(models.Candidates.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        candidates_deleted = record_to_delete.to_dict()
    else:
        candidates_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"candidates_deleted": candidates_deleted},
    }
    return res


async def delete_votes_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Votes)
    query = query.filter(and_(models.Votes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        votes_deleted = record_to_delete.to_dict()
    else:
        votes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"votes_deleted": votes_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request, db: Session
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJhaXNoOTg4OUB5b3BtYWlsLmNvbSIsICJ1c2VyX2lkIjogImU4NmY1YTUwMWE3NjQ3YThhOWM5ZGYwOTExZGI1ZTBkIiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMTMiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogImJvaWJ0dWdicnRiZ3ZqcnRiamtnYmprdGdiamt0IiwgInNpZ251cF9xdWVzdGlvbiI6IDAsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzc1NDY4NTQxLCAiZXhwaXJ5X3RpbWUiOiAxNzc1NDY4NTQxfTtsyicY7mhuzRcVhs5AQxLwasEbyecOEGz3VBUx9srnmdYFWjGqf7RKGgMCX3YHhNLyNuaZEBVsMkoPeZ17Vwo",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://api-release.beemerbenzbentley.site/sigma/api/v1/sso/auth/google/login?collection_id=coll_f54c8698c4844a0f93262a23607ba516",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """seQrQkY1XRiSojCz_SxyuSeiruPWj6ctGSDvKkbuIqE="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    # db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
