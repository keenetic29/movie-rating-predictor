package mlclient

import (
    "bytes"
    "encoding/json"
    "fmt"
    "net/http"
    "time"

    "movie-rating-backend/internal/domain"
)

type MLClient interface {
    Predict(movie *domain.MovieData) (float64, error)
}

type mlClient struct {
    baseURL    string
    httpClient *http.Client
}

func NewMLClient(baseURL string) MLClient {
    return &mlClient{
        baseURL: baseURL,
        httpClient: &http.Client{
            Timeout: 200 * time.Second,
        },
    }
}

func (c *mlClient) Predict(movie *domain.MovieData) (float64, error) {
    reqBody, err := json.Marshal(movie)
    if err != nil {
        return 0, fmt.Errorf("failed to marshal request: %w", err)
    }

    url := c.baseURL + "/predict"
    resp, err := c.httpClient.Post(url, "application/json", bytes.NewReader(reqBody))
    if err != nil {
        return 0, fmt.Errorf("failed to send request to ML service: %w", err)
    }
    defer resp.Body.Close()

    if resp.StatusCode != http.StatusOK {
        return 0, fmt.Errorf("ML service returned status %d", resp.StatusCode)
    }

    var result domain.PredictResponse
    if err := json.NewDecoder(resp.Body).Decode(&result); err != nil {
        return 0, fmt.Errorf("failed to decode ML response: %w", err)
    }

    return result.Rating, nil
}