package domain


type MovieData struct {
    Title            string `json:"title"`
    Description      string `json:"description"`
    Directors        string `json:"directors"`
    Writers          string `json:"writers"`
    Stars            string `json:"stars"`
    Genres           string `json:"genres"`
    Budget           int    `json:"budget"`
    RuntimeRaw       string `json:"runtime_raw"`
    ReleaseDate      string `json:"release_date"`
    CountriesOrigin  string `json:"countries_origin"`
    Languages        string `json:"languages"`
    MpaRating        string `json:"mpa_rating"`
    ProductionCompany string `json:"production_company"`
}