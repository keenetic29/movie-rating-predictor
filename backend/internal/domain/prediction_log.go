package domain

import (
    "time"
)

type PredictionLog struct {
    ID        uint      `gorm:"primarykey" json:"id"`
    CreatedAt time.Time `json:"created_at"`
    UpdatedAt time.Time `json:"updated_at"`

    ProjectID uint    `gorm:"not null;index" json:"project_id"`
    Rating    float64 `gorm:"not null" json:"rating"`
    // Store the input movie data as JSON
    InputData string `gorm:"type:text" json:"input_data"`
}