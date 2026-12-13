from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.schemas.user import UserResponse, UserProfile
from app.middleware.dependencies import get_current_user


router = APIRouter(
    prefix="/users",
    tags=["Users"],
)

def check_user_access(user_id: UUID, current_user: User):
    if current_user.role == "admin":
        return

    if current_user.id == user_id:
        return

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail={
            "code": "ACCESS_FORBIDDEN",
            "message": "Vous ne pouvez pas consulter ce profil.",
        },
    )

@router.get(
    "/{user_id}",
    response_model=UserResponse,
    responses={
        404: {"description": "Utilisateur introuvable"}
    },
)
def get_user(
    user_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    check_user_access(user_id, current_user)
    
    user = db.get(User, user_id)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "code": "USER_NOT_FOUND",
                "message": "Utilisateur introuvable.",
            },
        )

    return user

@router.get(
    "/{user_id}/profile",
    response_model=UserProfile,
    responses={
        404: {"description": "Utilisateur introuvable"}
    },
)
def get_user_profile(
    user_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    check_user_access(user_id, current_user)
    
    user = db.get(User, user_id)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "code": "USER_NOT_FOUND",
                "message": "Utilisateur introuvable.",
            },
        )

    return user