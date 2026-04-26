package jwt

import (
    "errors"
    "time"

    "github.com/golang-jwt/jwt/v5"
)

type JWTService interface {
    GenerateToken(userID uint) (string, error)
    ValidateToken(tokenString string) (uint, error)
}

type jwtService struct {
    secretKey []byte
}

func NewJWTService(secret string) JWTService {
    return &jwtService{secretKey: []byte(secret)}
}

func (s *jwtService) GenerateToken(userID uint) (string, error) {
    claims := jwt.MapClaims{
        "user_id": userID,
        "exp":     time.Now().Add(time.Hour * 72).Unix(),
    }
    token := jwt.NewWithClaims(jwt.SigningMethodHS256, claims)
    return token.SignedString(s.secretKey)
}

func (s *jwtService) ValidateToken(tokenString string) (uint, error) {
    token, err := jwt.Parse(tokenString, func(token *jwt.Token) (interface{}, error) {
        if _, ok := token.Method.(*jwt.SigningMethodHMAC); !ok {
            return nil, errors.New("unexpected signing method")
        }
        return s.secretKey, nil
    })

    if err != nil {
        return 0, err
    }

    if claims, ok := token.Claims.(jwt.MapClaims); ok && token.Valid {
        userIDFloat, ok := claims["user_id"].(float64)
        if !ok {
            return 0, errors.New("invalid user_id claim")
        }
        return uint(userIDFloat), nil
    }

    return 0, errors.New("invalid token")
}