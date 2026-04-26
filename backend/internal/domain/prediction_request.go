package domain

// PredictRequest is what we send to ML service.
type PredictRequest struct {
    MovieData
}

// PredictResponse is what we get back from ML service.
type PredictResponse struct {
    Rating float64 `json:"rating"`
}