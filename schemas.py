from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Users(BaseModel):
    email: Optional[str]=None
    password: Optional[str]=None
    voter_id_number: Optional[str]=None
    role: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: Optional[str]=None
    password: Optional[str]=None
    voter_id_number: Optional[str]=None
    role: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Elections(BaseModel):
    title: Optional[str]=None
    start_time_dt: Optional[Any]=None
    end_time_dt: Optional[Any]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadElections(BaseModel):
    title: Optional[str]=None
    start_time_dt: Optional[Any]=None
    end_time_dt: Optional[Any]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Candidates(BaseModel):
    election_id: Optional[Union[int, float]]=None
    name: Optional[str]=None
    party: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadCandidates(BaseModel):
    election_id: Optional[Union[int, float]]=None
    name: Optional[str]=None
    party: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Votes(BaseModel):
    election_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    encrypted_candidate_ref: Optional[str]=None
    receipt_token: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadVotes(BaseModel):
    election_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    encrypted_candidate_ref: Optional[str]=None
    receipt_token: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PutUsersId(BaseModel):
    id: int = Field(...)
    email: Optional[str]=None
    password: Optional[str]=None
    voter_id_number: Optional[str]=None
    role: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostVotes(BaseModel):
    election_id: Optional[int]=None
    user_id: Optional[int]=None
    encrypted_candidate_ref: Optional[str]=None
    receipt_token: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutVotesId(BaseModel):
    id: int = Field(...)
    election_id: Optional[int]=None
    user_id: Optional[int]=None
    encrypted_candidate_ref: Optional[str]=None
    receipt_token: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCandidates(BaseModel):
    election_id: Optional[Union[int, float]]=None
    name: Optional[str]=None
    party: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostElections(BaseModel):
    title: Optional[str]=None
    start_time_dt: Optional[str]=None
    end_time_dt: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutElectionsId(BaseModel):
    id: Union[int, float] = Field(...)
    title: Optional[str]=None
    start_time_dt: Optional[str]=None
    end_time_dt: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: Optional[str]=None
    password: Optional[str]=None
    voter_id_number: Optional[str]=None
    role: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCandidatesId(BaseModel):
    id: Union[int, float] = Field(...)
    election_id: Optional[Union[int, float]]=None
    name: Optional[str]=None
    party: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetVotesIdQueryParams(BaseModel):
    """Query parameter validation for get_votes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCandidatesIdQueryParams(BaseModel):
    """Query parameter validation for get_candidates_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetElectionsIdQueryParams(BaseModel):
    """Query parameter validation for get_elections_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteElectionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_elections_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCandidatesIdQueryParams(BaseModel):
    """Query parameter validation for delete_candidates_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteVotesIdQueryParams(BaseModel):
    """Query parameter validation for delete_votes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
