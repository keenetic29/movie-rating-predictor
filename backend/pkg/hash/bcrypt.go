package hash

import "golang.org/x/crypto/bcrypt"

type HashService interface {
    Hash(password string) (string, error)
    Compare(hashed, password string) error
}

type bcryptHash struct{}

func NewBcryptHash() HashService {
    return &bcryptHash{}
}

func (b *bcryptHash) Hash(password string) (string, error) {
    bytes, err := bcrypt.GenerateFromPassword([]byte(password), bcrypt.DefaultCost)
    return string(bytes), err
}

func (b *bcryptHash) Compare(hashed, password string) error {
    return bcrypt.CompareHashAndPassword([]byte(hashed), []byte(password))
}