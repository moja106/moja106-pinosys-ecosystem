from typing import Any
from pydantic import BaseModel, ConfigDict, Field

class RegisterIn(BaseModel):
    email: str = Field(min_length=5, max_length=320)
    password: str = Field(min_length=12, max_length=128)
    display_name: str = Field(min_length=1, max_length=160)

class LoginIn(BaseModel):
    email: str
    password: str

class OrganizationIn(BaseModel):
    name: str = Field(min_length=2, max_length=160)

class ProjectIn(BaseModel):
    title: str = Field(min_length=2, max_length=240)
    description: str = Field(default="", max_length=10000)
    objective: str = Field(default="", max_length=10000)
    status: str = Field(default="draft", pattern="^(draft|active|paused|completed|archived)$")

class RecordIn(BaseModel):
    project_id: str
    title: str = Field(min_length=2, max_length=240)
    record_type: str = Field(default="note", pattern="^(note|finding|question|activity|source)$")
    content: str = Field(default="", max_length=50000)
    status: str = Field(default="draft", pattern="^(draft|in-progress|review|final|archived)$")

class ProjectOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    organization_id: str
    title: str
    description: str
    objective: str
    status: str
    created_by: str

class RecordOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    organization_id: str
    project_id: str
    title: str
    record_type: str
    content: str
    status: str
    created_by: str

class RecordUpdateIn(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=240)
    content: str | None = Field(default=None, max_length=50000)
    status: str | None = Field(default=None, pattern="^(draft|in-progress|review|final|archived)$")


class OrganizationMemberIn(BaseModel):
    email: str = Field(min_length=5, max_length=320)
    role: str = Field(default="member", pattern="^(admin|member|viewer)$")


class OrganizationMemberRoleIn(BaseModel):
    role: str = Field(pattern="^(admin|member|viewer)$")


class ResearchArtifactIn(BaseModel):
    project_id: str
    artifact_type: str = Field(pattern="^(question|hypothesis|method|activity|observation|evidence|finding|argument|conclusion)$")
    title: str = Field(min_length=2, max_length=240)
    content: str = Field(default="", max_length=50000)
    status: str = Field(default="draft", pattern="^(draft|in-progress|review|final|archived)$")
    structured_data: dict[str, Any] = Field(default_factory=dict)
    provenance: dict[str, Any] = Field(default_factory=dict)


class ResearchArtifactVersionIn(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=240)
    content: str = Field(default="", max_length=50000)
    status: str = Field(default="draft", pattern="^(draft|in-progress|review|final|archived)$")
    structured_data: dict[str, Any] = Field(default_factory=dict)
    provenance: dict[str, Any] = Field(default_factory=dict)


class ResearchArtifactLinkIn(BaseModel):
    target_artifact_id: str
    relation_type: str = Field(pattern="^(investigates|motivates|tests|guides|produces|supports|challenges|premise_of|answers|qualifies)$")
