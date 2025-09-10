# Smart Shopping Assistant API

A high-performance Django API that scrapes Google Shopping for product information with real-time optimization features including async requests, caching, and parallel processing.

## Features

- **Fast Product Search**: Async web scraping for optimal performance
- **Product Information**: Name, brand, price, weight, store, and image
- **RESTful API**: Both GET and POST endpoints

## Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip (Python package installer)

### Step-by-Step Installation

1. **Create Project Directory**

   mkdir smart_shopping_project
   cd smart_shopping_project


2. **Create Virtual Environment**

   python -m venv venv
   
   # On Windows:
   venv\Scripts\activate
   
 

3. **Install Dependencies**

   pip install -r requirements.txt


4. **Set Up Django Project**

   python manage.py migrate


5. **Run the Server**

   python manage.py runserver


The API will be available at `http://127.0.0.1:8000/`

## API Endpoints

### 1. Product Search (GET)

GET /api/search/?query=365 WholeFoods Peanut Butter&max_results=10


### 2. Product Search (POST)

POST /api/search/
Content-Type: application/json

{
  "query": "365 WholeFoods Peanut Butter",
  "max_results": 10
}



### 3. API Information

GET /api/


## Response Format

json
{
  "status": "success",
  "query": "365 WholeFoods Peanut Butter",
  "results": [
    {
      "name": "365 WholeFoods Peanut Butter - Organic Natural",
      "brand": "365",
      "price": "$12.99",
      "weight": "16 oz",
      "image_url": "https://example.com/image.jpg",
      "store": "Whole Foods"
    }
  ],
  "count": 1,
  "cached": false,
  "response_time": "1.23s"
}


## Testing the API

Run the test script to verify everything is working:

python test_api.py


## Project Structure

smart_shopping_project/
├── manage.py
├── requirements.txt
├── test_api.py
├── README.md
├── smart_shopping/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
└── products/
    ├── __init__.py
    ├── apps.py
    ├── views.py
    ├── urls.py
    └── scraper.py


## Performance Optimizations

1. **Async Scraping**: Uses aiohttp for non-blocking HTTP requests
2. **Parallel Processing**: Multiple requests handled concurrently
3. **Error Recovery**: Fallback to sample data if scraping fails

## Usage Examples

### Using curl:

# GET request
curl "http://127.0.0.1:8000/api/search/?query=peanut butter&max_results=5"

# POST request
curl -X POST http://127.0.0.1:8000/api/search/ \
  -H "Content-Type: application/json" \
  -d '{"query": "peanut butter", "max_results": 5}'


### Using Python requests:

import requests

# GET request
response = requests.get('http://127.0.0.1:8000/api/search/', 
                       params={'query': 'peanut butter', 'max_results': 5})
data = response.json()

# POST request
response = requests.post('http://127.0.0.1:8000/api/search/',
                        json={'query': 'peanut butter', 'max_results': 5})
data = response.json()



