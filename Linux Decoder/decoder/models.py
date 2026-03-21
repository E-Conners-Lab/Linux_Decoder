from enum import Enum
from typing import Optional
from pydantic import BaseModel, field_validator


class TokenType(str, Enum):
    CMD = "cmd"
    SUB = "sub"
    SFLAG = "sflag"
    LFLAG = "lflag"
    VAL = "val"
    PIPE = "pipe"
    REDIR = "redir"


TOKEN_TYPE_LABELS = {
    TokenType.CMD: "base command",
    TokenType.SUB: "subcommand",
    TokenType.SFLAG: "short flag",
    TokenType.LFLAG: "long flag",
    TokenType.VAL: "argument / value",
    TokenType.PIPE: "pipe / operator",
    TokenType.REDIR: "redirect",
}

TOKEN_TYPE_COLORS = {
    TokenType.CMD: "green",
    TokenType.SUB: "magenta",
    TokenType.SFLAG: "yellow",
    TokenType.LFLAG: "cyan",
    TokenType.VAL: "white",
    TokenType.PIPE: "red",
    TokenType.REDIR: "bright_red",
}


class Token(BaseModel):
    token: str
    type: TokenType
    description: str
    long_equiv: Optional[str] = None
    short_equiv: Optional[str] = None
    note: Optional[str] = None


class DecodeResponse(BaseModel):
    summary: str
    tokens: list[Token]


class DecodeRequest(BaseModel):
    command: str

    @field_validator("command")
    @classmethod
    def command_must_be_non_empty(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("command must not be empty")
        if len(v) > 2000:
            raise ValueError("command must be 2000 characters or fewer")
        return v
