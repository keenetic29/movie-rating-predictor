package usecase

import (
    "errors"

    "movie-rating-backend/internal/domain"
    "movie-rating-backend/pkg/hash"
    "movie-rating-backend/pkg/jwt"
    "movie-rating-backend/internal/repository"
)

type AuthUsecase interface {
    Register(req *domain.RegisterRequest) (*domain.AuthResponse, error)
    Login(req *domain.LoginRequest) (*domain.AuthResponse, error)
    GetUserByID(userID uint) (*domain.User, error)
}

type authUsecase struct {
    userRepo repository.UserRepository
    hash     hash.HashService
    jwt      jwt.JWTService
}

func NewAuthUsecase(userRepo repository.UserRepository, hash hash.HashService, jwt jwt.JWTService) AuthUsecase {
    return &authUsecase{
        userRepo: userRepo,
        hash:     hash,
        jwt:      jwt,
    }
}

func (u *authUsecase) Register(req *domain.RegisterRequest) (*domain.AuthResponse, error) {
    // Проверка существующего пользователя
    existing, _ := u.userRepo.FindByEmail(req.Email)
    if existing != nil {
        return nil, errors.New("user with this email already exists")
    }

    hashedPassword, err := u.hash.Hash(req.Password)
    if err != nil {
        return nil, errors.New("failed to hash password")
    }

    user := &domain.User{
        FirstName:    req.FirstName,
        LastName:     req.LastName,
        Company:      req.Company,
        Email:        req.Email,
        PasswordHash: hashedPassword,
    }

    if err := u.userRepo.Create(user); err != nil {
        return nil, errors.New("failed to create user")
    }

    token, err := u.jwt.GenerateToken(user.ID)
    if err != nil {
        return nil, errors.New("failed to generate token")
    }

    return &domain.AuthResponse{
        Token: token,
        User:  *user,
    }, nil
}

func (u *authUsecase) Login(req *domain.LoginRequest) (*domain.AuthResponse, error) {
    user, err := u.userRepo.FindByEmail(req.Email)
    if err != nil {
        return nil, errors.New("invalid credentials")
    }
    if user == nil {
        return nil, errors.New("invalid credentials")
    }

    if err := u.hash.Compare(user.PasswordHash, req.Password); err != nil {
        return nil, errors.New("invalid credentials")
    }

    token, err := u.jwt.GenerateToken(user.ID)
    if err != nil {
        return nil, errors.New("failed to generate token")
    }

    return &domain.AuthResponse{
        Token: token,
        User:  *user,
    }, nil
}

func (u *authUsecase) GetUserByID(userID uint) (*domain.User, error) {
    user, err := u.userRepo.FindByID(userID)
    if err != nil {
        return nil, err
    }
    if user == nil {
        return nil, errors.New("user not found")
    }
    return user, nil
}