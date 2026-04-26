package domain

import (
    "time"

    "gorm.io/gorm"
)

type Project struct {
    ID        uint           `gorm:"primarykey" json:"id"`
    CreatedAt time.Time      `json:"created_at"`
    UpdatedAt time.Time      `json:"updated_at"`
    DeletedAt gorm.DeletedAt `gorm:"index" json:"-"`

    Name   string `gorm:"not null" json:"name"`
    UserID uint   `gorm:"not null;index" json:"user_id"`
    User   User   `json:"-"`
}

type CreateProjectRequest struct {
    Name string `json:"name" binding:"required"`
}

type ProjectResponse struct {
    ID        uint      `json:"id"`
    Name      string    `json:"name"`
    CreatedAt time.Time `json:"created_at"`
    UpdatedAt time.Time `json:"updated_at"`
}