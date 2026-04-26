import os
import json
import re
import pickle
import joblib
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.preprocessing import StandardScaler, LabelEncoder, PolynomialFeatures
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from transformers import BertTokenizer, BertModel
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset
import warnings
warnings.filterwarnings('ignore')


class DatasetStats:
    """Класс для хранения статистик датасета, необходимых для инференса"""

    def __init__(self):
        self.runtime_median = 120
        self.budget_median = 0
        self.release_year_median = 2000
        self.top_genres = []
        self.top_directors = []
        self.top_actors = []
        self.top_production_companies = []
        self.top_countries = []
        self.language_stats = {}
        self.award_stats = {
            'oscar_wins_mean': 0,
            'nominations_mean': 0,
            'has_major_award_prob': 0
        }

    def fit(self, df):
        """Вычисление статистик на тренировочных данных"""
        print("📊 Вычисление статистик датасета...")

        # Runtime
        if 'runtime' in df.columns:
            self.runtime_median = df['runtime'].median()

        # Budget
        if 'budget' in df.columns:
            self.budget_median = df['budget'].median()

        # Release year
        if 'release_year' in df.columns:
            self.release_year_median = df['release_year'].median()

        # Genres
        if 'genres_list' in df.columns:
            all_genres = []
            for genres in df['genres_list']:
                all_genres.extend(genres)
            self.top_genres = pd.Series(all_genres).value_counts().head(20).index.tolist()

        # Directors
        if 'directors' in df.columns:
            all_directors = []
            for d in df['directors'].dropna():
                try:
                    if isinstance(d, str):
                        if d.startswith('['):
                            directors = eval(d)
                        else:
                            directors = [x.strip() for x in d.split(',')]
                        all_directors.extend(directors)
                except:
                    pass
            self.top_directors = pd.Series(all_directors).value_counts().head(100).index.tolist()

        # Actors
        if 'stars' in df.columns:
            all_actors = []
            for a in df['stars'].dropna():
                try:
                    if isinstance(a, str):
                        if a.startswith('['):
                            actors = eval(a)
                        else:
                            actors = [x.strip() for x in a.split(',')[:5]]
                        all_actors.extend(actors)
                except:
                    pass
            self.top_actors = pd.Series(all_actors).value_counts().head(200).index.tolist()

        # Production companies
        if 'production_company' in df.columns:
            self.top_production_companies = df['production_company'].value_counts().head(50).index.tolist()

        # Countries
        if 'countries_origin' in df.columns:
            all_countries = []
            for c in df['countries_origin'].dropna():
                try:
                    if isinstance(c, str):
                        if c.startswith('['):
                            countries = eval(c)
                        else:
                            countries = [x.strip() for x in c.split(',')]
                        all_countries.extend(countries)
                except:
                    pass
            self.top_countries = pd.Series(all_countries).value_counts().head(20).index.tolist()

        # Languages
        if 'languages' in df.columns:
            all_langs = []
            for l in df['languages'].dropna():
                try:
                    if isinstance(l, str):
                        if l.startswith('['):
                            langs = eval(l)
                        else:
                            langs = [x.strip() for x in l.split(',')]
                        all_langs.extend(langs)
                except:
                    pass
            lang_counts = pd.Series(all_langs).value_counts()
            self.language_stats = {
                'top_languages': lang_counts.head(10).index.tolist(),
                'is_english_prob': (all_langs.count('English') / len(all_langs)) if all_langs else 0,
                'avg_language_count': np.mean([len(x) for x in df['languages_list']]) if 'languages_list' in df else 1
            }

        # Award stats
        if 'oscar_wins' in df.columns:
            self.award_stats['oscar_wins_mean'] = df['oscar_wins'].mean()
        if 'total_nominations' in df.columns:
            self.award_stats['nominations_mean'] = df['total_nominations'].mean()
        if 'has_major_award' in df.columns:
            self.award_stats['has_major_award_prob'] = df['has_major_award'].mean()

        print(f"✅ Статистики вычислены:")
        print(f"  • Runtime median: {self.runtime_median:.0f} мин")
        print(f"  • Budget median: ${self.budget_median:,.0f}")
        print(f"  • Top genres: {len(self.top_genres)}")
        print(f"  • Top directors: {len(self.top_directors)}")
        print(f"  • Top actors: {len(self.top_actors)}")

        return self

    def save(self, path):
        """Сохранение статистик"""
        with open(path, 'wb') as f:
            pickle.dump(self, f)
        print(f"✅ Статистики сохранены в {path}")

    def load(self, path):
        """Загрузка статистик"""
        with open(path, 'rb') as f:
            stats = pickle.load(f)
        self.__dict__.update(stats.__dict__)
        print(f"✅ Статистики загружены из {path}")
        return self
    


import sys
sys.modules['__main__'].DatasetStats = DatasetStats
sys.modules['__mp_main__'].DatasetStats = DatasetStats



class DeepNeuralNetwork(nn.Module):
    """Глубокая нейронная сеть для регрессии"""

    def __init__(self, input_dim, hidden_dims=[1024, 512, 256, 128], dropout=0.3):
        super(DeepNeuralNetwork, self).__init__()

        self.input_dim = input_dim
        layers = []
        prev_dim = input_dim

        for hidden_dim in hidden_dims:
            layers.append(nn.Linear(prev_dim, hidden_dim))
            layers.append(nn.BatchNorm1d(hidden_dim))
            layers.append(nn.ReLU())
            layers.append(nn.Dropout(dropout))
            prev_dim = hidden_dim

        layers.append(nn.Linear(prev_dim, 1))

        self.network = nn.Sequential(*layers)

    def forward(self, x):
        return self.network(x).squeeze()

print("✅ Класс DeepNeuralNetwork готов")





class ImprovedDataPreprocessor:
    """Улучшенный препроцессор с поддержкой train/inference режимов"""

    def __init__(self, save_path):
        self.save_path = save_path
        self.label_encoders = {}
        self.dataset_stats = DatasetStats()

        # TF-IDF векторайзеры
        self.tfidf_vectorizer = TfidfVectorizer(max_features=3000, stop_words='english')
        self.tfidf_actors = TfidfVectorizer(max_features=500, stop_words='english')
        self.tfidf_genres = TfidfVectorizer(max_features=100)
        self.tfidf_languages = TfidfVectorizer(max_features=50)
        self.tfidf_directors = TfidfVectorizer(max_features=200)
        self.tfidf_writers = TfidfVectorizer(max_features=200)

        # Для снижения размерности
        self.svd = TruncatedSVD(n_components=50, random_state=42)
        self.scaler = StandardScaler()
        self.poly_features = PolynomialFeatures(degree=2, interaction_only=True, include_bias=False)

        # BERT
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        
        local_model_path = "./bert-base-uncased"
        self.bert_tokenizer = BertTokenizer.from_pretrained(local_model_path)
        self.bert_model = BertModel.from_pretrained(local_model_path).to(self.device)
        self.bert_model.eval()

        # Флаги
        self._tfidf_fitted = False
        self._tfidf_actors_fitted = False
        self._tfidf_genres_fitted = False
        self._tfidf_languages_fitted = False
        self._tfidf_directors_fitted = False
        self._tfidf_writers_fitted = False
        self._svd_fitted = False
        self._poly_fitted = False

        print(f"✅ Препроцессор инициализирован, устройство: {self.device}")

    def load_and_preprocess(self, file_path, sample_size=None, mode='train'):
        """Загрузка и первичная предобработка"""
        print(f"📂 Загрузка данных (режим: {mode})...")

        if sample_size:
            df = pd.read_csv(file_path, nrows=sample_size)
        else:
            df = pd.read_csv(file_path)

        print(f"✅ Загружено {len(df)} записей")

        if mode == 'train':
            df = self._clean_data_train(df)
        else:
            df = self._clean_data_inference(df)

        return df

    def _clean_data_train(self, df):
        """Очистка данных в режиме обучения (вычисляем статистики)"""
        print("🛠️ Очистка данных (режим обучения)...")

        # Переименовываем колонки
        column_mapping = {
            'rating': 'imdb_rating',
            'votes': 'vote_count',
            'duration': 'runtime_raw',
            'mpa': 'mpa_rating',
            'description': 'description',
            'title': 'title',
            'directors': 'directors',
            'writers': 'writers',
            'stars': 'stars',
            'budget': 'budget',
            'gross_worldwide': 'revenue',
            'gross_us_canada': 'revenue_us',
            'opening_weekend_gross': 'opening_weekend',
            'release_date': 'release_date',
            'countries_origin': 'countries_origin',
            'production_companies': 'production_company',
            'filming_locations': 'filming_locations',
            'languages': 'languages',
            'genres': 'genres',
            'awards_content': 'awards_content'
        }

        for old_col, new_col in column_mapping.items():
            if old_col in df.columns and new_col not in df.columns:
                df[new_col] = df[old_col]

        # Удаляем строки без рейтинга
        if 'imdb_rating' in df.columns:
            df['imdb_rating'] = pd.to_numeric(df['imdb_rating'], errors='coerce')
            df = df.dropna(subset=['imdb_rating'])

        # Извлекаем год
        if 'release_date' in df.columns:
            df['release_year'] = pd.to_datetime(df['release_date'], errors='coerce').dt.year

        # Обработка длительности
        if 'runtime_raw' in df.columns:
            df['runtime'] = self._convert_runtime(df['runtime_raw'])
        else:
            df['runtime'] = np.nan

        # Обработка бюджета (ТОЛЬКО ЕСЛИ ЕСТЬ КОЛОНКА)
        if 'budget' in df.columns:
            df['budget'] = self._clean_currency(df['budget'])
        else:
            df['budget'] = 0

        # Обработка жанров
        if 'genres' in df.columns:
            df['genres_list'] = self._parse_list_column(df['genres'])

            # Создаем бинарные признаки для топ-жанров (будет обновлено после вычисления статистик)
            all_genres = []
            for genres in df['genres_list']:
                all_genres.extend(genres)
            top_genres = pd.Series(all_genres).value_counts().head(20).index.tolist()

            for genre in top_genres:
                df[f'genre_{genre}'] = df['genres_list'].apply(lambda x: 1 if genre in x else 0)

        # Обработка языков
        if 'languages' in df.columns:
            df['languages_list'] = self._parse_list_column(df['languages'])
            df['is_english'] = df['languages_list'].apply(lambda x: 1 if 'English' in x else 0)
            df['language_count'] = df['languages_list'].apply(len)

        # Обработка стран
        if 'countries_origin' in df.columns:
            df['countries_list'] = self._parse_list_column(df['countries_origin'])

        # Извлечение признаков из наград
        df = self._extract_award_features(df)

        # ВЫЧИСЛЯЕМ И СОХРАНЯЕМ СТАТИСТИКИ
        self.dataset_stats.fit(df)

        # Заполняем пропуски с использованием вычисленных статистик
        df = self._fill_missing_with_stats(df)

        print("✅ Очистка данных завершена")
        return df

    def _clean_data_inference(self, df):
        """Очистка данных в режиме инференса (используем сохраненные статистики)"""
        print("🛠️ Очистка данных (режим инференса)...")

        # То же переименование колонок
        column_mapping = {
            'rating': 'imdb_rating',
            'votes': 'vote_count',
            'duration': 'runtime_raw',
            'mpa': 'mpa_rating',
            'description': 'description',
            'title': 'title',
            'directors': 'directors',
            'writers': 'writers',
            'stars': 'stars',
            'budget': 'budget',
            'release_date': 'release_date',
            'countries_origin': 'countries_origin',
            'production_companies': 'production_company',
            'languages': 'languages',
            'genres': 'genres'
        }

        for old_col, new_col in column_mapping.items():
            if old_col in df.columns and new_col not in df.columns:
                df[new_col] = df[old_col]

        # Извлекаем год
        if 'release_date' in df.columns:
            df['release_year'] = pd.to_datetime(df['release_date'], errors='coerce').dt.year

        # Обработка длительности с использованием сохраненной медианы
        if 'runtime_raw' in df.columns:
            df['runtime'] = self._convert_runtime(df['runtime_raw'])
        else:
            df['runtime'] = self.dataset_stats.runtime_median

        # Обработка бюджета
        if 'budget' in df.columns:
            df['budget'] = self._clean_currency(df['budget'])
            df['budget'] = df['budget'].fillna(self.dataset_stats.budget_median)
        else:
            df['budget'] = self.dataset_stats.budget_median

        # Обработка жанров - создаем признаки только для топ-жанров из обучения
        if 'genres' in df.columns:
            df['genres_list'] = self._parse_list_column(df['genres'])

            # Создаем бинарные признаки для жанров, которые были в обучении
            for genre in self.dataset_stats.top_genres:
                df[f'genre_{genre}'] = df['genres_list'].apply(lambda x: 1 if genre in x else 0)

        # Обработка языков
        if 'languages' in df.columns:
            df['languages_list'] = self._parse_list_column(df['languages'])
            df['is_english'] = df['languages_list'].apply(lambda x: 1 if 'English' in x else 0)
            df['language_count'] = df['languages_list'].apply(len)
        else:
            df['is_english'] = self.dataset_stats.language_stats.get('is_english_prob', 0)
            df['language_count'] = self.dataset_stats.language_stats.get('avg_language_count', 1)

        # Признаки наград (заполняем средними из обучения)
        df['oscar_wins'] = self.dataset_stats.award_stats['oscar_wins_mean']
        df['total_nominations'] = self.dataset_stats.award_stats['nominations_mean']
        df['has_major_award'] = self.dataset_stats.award_stats['has_major_award_prob']
        df['award_score'] = df['oscar_wins'] * 2 + df['total_nominations'] * 0.5 + df['has_major_award'] * 3

        print("✅ Очистка данных в режиме инференса завершена")
        return df

    def _convert_runtime(self, series):
        """Конвертация длительности из формата '1h 30m' в минуты"""
        def convert(value):
            if pd.isna(value):
                return np.nan
            value = str(value)
            total = 0
            hours = re.search(r'(\d+)h', value)
            minutes = re.search(r'(\d+)m', value)
            if hours:
                total += int(hours.group(1)) * 60
            if minutes:
                total += int(minutes.group(1))
            return total if total > 0 else np.nan

        return series.apply(convert)

    def _clean_currency(self, series):
        """Очистка валютных значений"""
        def clean(value):
            if pd.isna(value):
                return np.nan
            if isinstance(value, str):
                value = re.sub(r'[$,\s]', '', value)
                value = re.sub(r'\(estimated\)', '', value)
                try:
                    return float(value)
                except:
                    return np.nan
            return value

        return series.apply(clean)

    def _parse_list_column(self, series):
        """Парсинг колонок, которые хранятся как списки"""
        def parse(value):
            if pd.isna(value):
                return []
            try:
                if isinstance(value, str):
                    if value.startswith('['):
                        return eval(value)
                    else:
                        return [x.strip() for x in value.split(',')]
                return []
            except:
                return []

        return series.apply(parse)

    def _extract_award_features(self, df):
        """Извлечение признаков из информации о наградах"""
        if 'awards_content' in df.columns:
            def count_oscars(text):
                if pd.isna(text):
                    return 0
                text = str(text).lower()
                return min(text.count('oscar') + text.count('academy award'), 10)

            def count_nominations(text):
                if pd.isna(text):
                    return 0
                text = str(text).lower()
                return min(text.count('nomination') + text.count('nominee'), 10)

            def has_major_award(text):
                if pd.isna(text):
                    return 0
                text = str(text).lower()
                major = ['oscar', 'golden globe', 'bafta', 'emmy', 'grammy', 'cannes', 'venice']
                return 1 if any(award in text for award in major) else 0

            df['oscar_wins'] = df['awards_content'].apply(count_oscars)
            df['total_nominations'] = df['awards_content'].apply(count_nominations)
            df['has_major_award'] = df['awards_content'].apply(has_major_award)
            df['award_score'] = df['oscar_wins'] * 2 + df['total_nominations'] * 0.5 + df['has_major_award'] * 3
        else:
            df['oscar_wins'] = 0
            df['total_nominations'] = 0
            df['has_major_award'] = 0
            df['award_score'] = 0

        return df

    def _fill_missing_with_stats(self, df):
        """Заполнение пропусков сохраненными статистиками"""
        # Заполняем runtime
        if 'runtime' in df.columns:
            df['runtime'] = df['runtime'].fillna(self.dataset_stats.runtime_median)
            df['runtime'] = df['runtime'].fillna(120)  # Fallback

        # Заполняем год
        if 'release_year' in df.columns:
            df['release_year'] = df['release_year'].fillna(self.dataset_stats.release_year_median)
            df['release_year'] = df['release_year'].fillna(2000)

        # Заполняем бюджет
        if 'budget' in df.columns:
            df['budget'] = df['budget'].fillna(self.dataset_stats.budget_median)
            df['budget'] = df['budget'].fillna(0)

        return df

    def remove_post_release_features(self, df):
        """Удаление пост-релизных признаков"""
        post_release_cols = [
            'vote_count', 'votes', 'revenue', 'revenue_us', 'opening_weekend',
            'gross_worldwide', 'gross_us_canada', 'opening_weekend_gross',
            'revenue_log', 'revenue_us_log', 'opening_weekend_log',
            'revenue_ratio', 'vote_count_log'
        ]

        for col in post_release_cols:
            if col in df.columns:
                df = df.drop(columns=[col])

        return df

    def extract_actor_features(self, df):
        """TF-IDF для актеров"""
        actor_texts = []
        for idx, row in df.iterrows():
            if 'stars' in row and pd.notna(row['stars']):
                try:
                    if isinstance(row['stars'], str):
                        if row['stars'].startswith('['):
                            actors = eval(row['stars'])
                        else:
                            actors = [a.strip() for a in row['stars'].split(',')[:5]]
                        actor_texts.append(' '.join([str(a) for a in actors]))
                    else:
                        actor_texts.append('')
                except:
                    actor_texts.append('')
            else:
                actor_texts.append('')

        if not self._tfidf_actors_fitted:
            actor_features = self.tfidf_actors.fit_transform(actor_texts)
            self._tfidf_actors_fitted = True
        else:
            actor_features = self.tfidf_actors.transform(actor_texts)

        actor_df = pd.DataFrame(
            actor_features.toarray(),
            columns=[f'actor_{i}' for i in range(actor_features.shape[1])],
            index=df.index
        )

        return actor_df

    def extract_text_features(self, df):
        """Извлечение текстовых признаков из описания и названия (TF-IDF + SVD)"""
        text_data = []
        for idx, row in df.iterrows():
            parts = []
            if 'description' in row and pd.notna(row['description']):
                parts.append(str(row['description']))
            if 'title' in row and pd.notna(row['title']):
                parts.append(str(row['title']))
            text_data.append(' '.join(parts) if parts else '')

        if not self._tfidf_fitted:
            tfidf_features = self.tfidf_vectorizer.fit_transform(text_data)
            self._tfidf_fitted = True
        else:
            tfidf_features = self.tfidf_vectorizer.transform(text_data)

        if not self._svd_fitted:
            text_features = self.svd.fit_transform(tfidf_features)
            self._svd_fitted = True
        else:
            text_features = self.svd.transform(tfidf_features)

        text_df = pd.DataFrame(
            text_features,
            columns=[f'text_{i}' for i in range(text_features.shape[1])],
            index=df.index
        )

        return text_df

    def extract_bert_features(self, texts, batch_size=16):
        """Извлечение BERT признаков"""

        all_features = []

        for i in range(0, len(texts), batch_size):
            batch = texts[i:i+batch_size]
            inputs = self.bert_tokenizer(
                batch, padding=True, truncation=True, max_length=64, return_tensors='pt'
            ).to(self.device)

            with torch.no_grad():
                outputs = self.bert_model(**inputs)
                embeddings = outputs.last_hidden_state.mean(dim=1).cpu().numpy()
                all_features.append(embeddings)

        features = np.vstack(all_features) 

        return features

    def create_polynomial_features(self, df):
        """Создание полиномиальных признаков (ТОЛЬКО до-релизные)"""
        # Только признаки, доступные до выхода фильма
        available_features = ['budget', 'runtime', 'release_year']
        available_features = [f for f in available_features if f in df.columns]

        # Добавляем признаки жанров
        genre_cols = [col for col in df.columns if col.startswith('genre_')]
        available_features.extend(genre_cols[:5])  # Берем топ-5 жанров

        if len(available_features) < 2:
            return pd.DataFrame(index=df.index)

        feature_data = df[available_features].fillna(0).values

        if not self._poly_fitted:
            poly = self.poly_features.fit_transform(feature_data)
            self._poly_fitted = True
        else:
            poly = self.poly_features.transform(feature_data)

        # Берем только взаимодействия (не исходные признаки)
        n_original = len(available_features)
        n_interactions = poly.shape[1] - n_original - 1  # -1 для bias

        if n_interactions <= 0:
            return pd.DataFrame(index=df.index)

        poly_df = pd.DataFrame(
            poly[:, n_original+1:n_original+1+n_interactions],
            columns=[f'poly_{i}' for i in range(n_interactions)],
            index=df.index
        )

        return poly_df

    def create_feature_crosses(self, df):
        """Создание crossing признаков (до-релизные)"""
        crosses = pd.DataFrame(index=df.index)

        # Бюджет × Жанр
        if 'budget' in df.columns:
            genre_cols = [col for col in df.columns if col.startswith('genre_')]
            for genre in genre_cols[:10]:
                crosses[f'budget_x_{genre}'] = df['budget'] * df[genre]

        # Runtime × Жанр
        if 'runtime' in df.columns:
            genre_cols = [col for col in df.columns if col.startswith('genre_')]
            for genre in genre_cols[:5]:
                crosses[f'runtime_x_{genre}'] = df['runtime'] * df[genre]

        # Год × Жанр
        if 'release_year' in df.columns:
            genre_cols = [col for col in df.columns if col.startswith('genre_')]
            for genre in genre_cols[:5]:
                crosses[f'year_x_{genre}'] = df['release_year'] * df[genre]

        return crosses

    def encode_categorical(self, df, columns, fit=True):
        """Кодирование категориальных признаков"""
        encoded_dfs = []

        for col in columns:
            if col not in df.columns:
                continue

            if col in ['directors', 'writers', 'stars', 'production_company']:
                def extract_top(people_list):
                    if pd.isna(people_list):
                        return 'Unknown'
                    try:
                        if isinstance(people_list, str):
                            if people_list.startswith('['):
                                people = eval(people_list)
                            else:
                                people = [p.strip() for p in people_list.split(',')]
                            if people:
                                return people[0][:30]  # Берем первого
                        return 'Unknown'
                    except:
                        return 'Unknown'

                processed = df[col].apply(extract_top)
            else:
                processed = df[col].fillna('Unknown').astype(str)

            if fit:
                self.label_encoders[col] = LabelEncoder()
                # Ограничиваем количество категорий
                value_counts = processed.value_counts()
                top_values = value_counts.head(100).index
                processed = processed.apply(lambda x: x if x in top_values else 'Other')
                encoded = self.label_encoders[col].fit_transform(processed)
            else:
                known = set(self.label_encoders[col].classes_)
                processed = processed.apply(lambda x: x if x in known else 'Other')
                encoded = self.label_encoders[col].transform(processed)

            encoded_df = pd.DataFrame(
                encoded, columns=[f'{col}_encoded'], index=df.index
            )
            encoded_dfs.append(encoded_df)

        if encoded_dfs:
            return pd.concat(encoded_dfs, axis=1)
        return pd.DataFrame(index=df.index)

    def prepare_features(self, df, fit=True, use_bert=True):
        """
        Подготовка всех признаков
        ВНИМАНИЕ: use_bert=True использует ТОЛЬКО BERT для текста
                  use_bert=False использует ТОЛЬКО TF-IDF + SVD для текста
        """
        print("\n" + "="*60)
        print("🔧 ПОДГОТОВКА ПРИЗНАКОВ")
        print("="*60)

        # Удаляем пост-релизные признаки
        df = self.remove_post_release_features(df)

        # Добавляем log трансформации для бюджета
        if 'budget' in df.columns:
            df['budget_log'] = np.log1p(df['budget'].clip(lower=0))
            df['budget_missing'] = (df['budget'] == 0).astype(int)

        # Добавляем runtime признаки
        if 'runtime' in df.columns:
            df['runtime_missing'] = (df['runtime'] == self.dataset_stats.runtime_median).astype(int)

        features = []
        feature_names = []

        # 1. Числовые признаки (ТОЛЬКО ДО-РЕЛИЗНЫЕ)
        numeric_cols = [
            'budget_log', 'runtime', 'release_year',
            'budget_missing', 'runtime_missing',
            'is_english', 'language_count',
            'oscar_wins', 'total_nominations', 'has_major_award', 'award_score'
        ]

        # Добавляем жанры
        genre_cols = [col for col in df.columns if col.startswith('genre_')]
        numeric_cols.extend(genre_cols)

        available_numeric = [col for col in numeric_cols if col in df.columns]
        numeric_features = df[available_numeric].fillna(0)

        if fit:
            numeric_scaled = self.scaler.fit_transform(numeric_features)
        else:
            numeric_scaled = self.scaler.transform(numeric_features)

        numeric_df = pd.DataFrame(
            numeric_scaled,
            columns=[f'num_{col}' for col in available_numeric],
            index=df.index
        )
        features.append(numeric_df)
        feature_names.append(f"Числовые ({len(available_numeric)})")

        # 2. Категориальные признаки
        cat_cols = ['mpa_rating', 'production_company', 'countries_origin']
        available_cat = [col for col in cat_cols if col in df.columns]

        if available_cat:
            cat_features = self.encode_categorical(df, available_cat, fit)
            if not cat_features.empty:
                features.append(cat_features)
                feature_names.append(f"Категориальные ({cat_features.shape[1]})")

        # 3. TF-IDF для актеров
        actor_features = self.extract_actor_features(df)
        features.append(actor_features)
        feature_names.append(f"Актеры TF-IDF ({actor_features.shape[1]})")

        # 4. Полиномиальные признаки
        poly_features = self.create_polynomial_features(df)
        if not poly_features.empty:
            features.append(poly_features)
            feature_names.append(f"Полиномиальные ({poly_features.shape[1]})")

        # 5. Crossing признаки
        crosses = self.create_feature_crosses(df)
        if not crosses.empty:
            features.append(crosses)
            feature_names.append(f"Crossing ({crosses.shape[1]})")

        # 6. Текстовые признаки - ВЫБОР МЕЖДУ BERT И TF-IDF
        if use_bert:
            # Используем ТОЛЬКО BERT
            texts = []
            for idx, row in df.iterrows():
                parts = []
                if 'description' in row and pd.notna(row['description']):
                    parts.append(str(row['description'])[:200])
                if 'title' in row and pd.notna(row['title']):
                    parts.append(str(row['title']))
                texts.append(' '.join(parts) if parts else '')

            bert_features = self.extract_bert_features(texts)
            bert_df = pd.DataFrame(
                bert_features,
                columns=[f'bert_{i}' for i in range(bert_features.shape[1])],
                index=df.index
            )
            features.append(bert_df)
            feature_names.append(f"BERT ({bert_features.shape[1]})")
        else:
            # Используем ТОЛЬКО TF-IDF + SVD
            text_features = self.extract_text_features(df)
            features.append(text_features)
            feature_names.append(f"Текстовые SVD ({text_features.shape[1]})")

        X = pd.concat(features, axis=1)
        y = df['imdb_rating'].values if 'imdb_rating' in df.columns else None

        print("\n" + "-"*60)
        print("📊 ИТОГО ПРИЗНАКОВ:")
        for name in feature_names:
            print(f"  • {name}")
        print(f"\n  • ВСЕГО: {X.shape[1]} признаков")
        print("-"*60)

        return X, y

    def save_preprocessors(self):
        """Сохранение препроцессоров"""
        preprocessor_path = os.path.join(self.save_path, 'preprocessors')
        os.makedirs(preprocessor_path, exist_ok=True)

        # Сохраняем TF-IDF
        joblib.dump(self.tfidf_vectorizer, os.path.join(preprocessor_path, 'tfidf.pkl'))
        joblib.dump(self.tfidf_actors, os.path.join(preprocessor_path, 'tfidf_actors.pkl'))
        joblib.dump(self.tfidf_genres, os.path.join(preprocessor_path, 'tfidf_genres.pkl'))
        joblib.dump(self.tfidf_languages, os.path.join(preprocessor_path, 'tfidf_languages.pkl'))

        # Сохраняем SVD и Scaler
        joblib.dump(self.svd, os.path.join(preprocessor_path, 'svd.pkl'))
        joblib.dump(self.scaler, os.path.join(preprocessor_path, 'scaler.pkl'))

        # Сохраняем энкодеры
        joblib.dump(self.label_encoders, os.path.join(preprocessor_path, 'label_encoders.pkl'))

        # Сохраняем полиномиальные признаки если есть
        if self._poly_fitted:
            joblib.dump(self.poly_features, os.path.join(preprocessor_path, 'poly_features.pkl'))

        # Сохраняем статистики датасета
        self.dataset_stats.save(os.path.join(preprocessor_path, 'dataset_stats.pkl'))

        # Сохраняем состояние
        with open(os.path.join(preprocessor_path, 'fitted_state.json'), 'w') as f:
            json.dump({
                'tfidf_fitted': self._tfidf_fitted,
                'tfidf_actors_fitted': self._tfidf_actors_fitted,
                'tfidf_genres_fitted': self._tfidf_genres_fitted,
                'tfidf_languages_fitted': self._tfidf_languages_fitted,
                'svd_fitted': self._svd_fitted,
                'poly_fitted': self._poly_fitted
            }, f)

        print("✅ Все препроцессоры сохранены")

    def load_preprocessors(self):
        """Загрузка препроцессоров"""
        preprocessor_path = os.path.join(self.save_path, 'preprocessors')

        # Загружаем TF-IDF
        self.tfidf_vectorizer = joblib.load(os.path.join(preprocessor_path, 'tfidf.pkl'))
        self.tfidf_actors = joblib.load(os.path.join(preprocessor_path, 'tfidf_actors.pkl'))
        self.tfidf_genres = joblib.load(os.path.join(preprocessor_path, 'tfidf_genres.pkl'))
        self.tfidf_languages = joblib.load(os.path.join(preprocessor_path, 'tfidf_languages.pkl'))

        # Загружаем SVD и Scaler
        self.svd = joblib.load(os.path.join(preprocessor_path, 'svd.pkl'))
        self.scaler = joblib.load(os.path.join(preprocessor_path, 'scaler.pkl'))

        # Загружаем энкодеры
        self.label_encoders = joblib.load(os.path.join(preprocessor_path, 'label_encoders.pkl'))

        # Загружаем полиномиальные признаки
        poly_path = os.path.join(preprocessor_path, 'poly_features.pkl')
        if os.path.exists(poly_path):
            self.poly_features = joblib.load(poly_path)
            self._poly_fitted = True

        # Загружаем статистики датасета
        stats_path = os.path.join(preprocessor_path, 'dataset_stats.pkl')
        if os.path.exists(stats_path):
            self.dataset_stats.load(stats_path)

        # Загружаем состояние
        with open(os.path.join(preprocessor_path, 'fitted_state.json'), 'r') as f:
            state = json.load(f)
            self._tfidf_fitted = state['tfidf_fitted']
            self._tfidf_actors_fitted = state['tfidf_actors_fitted']
            self._tfidf_genres_fitted = state['tfidf_genres_fitted']
            self._tfidf_languages_fitted = state['tfidf_languages_fitted']
            self._svd_fitted = state['svd_fitted']

        print("✅ Все препроцессоры загружены")
        return self