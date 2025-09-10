import asyncio
import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.core.cache import cache
from django.utils.decorators import method_decorator
from django.views import View
from .scraper import ProductScraper
import hashlib
import time

class ProductSearchView(View):
    
    @method_decorator(csrf_exempt)
    def dispatch(self, request, *args, **kwargs):
        return super().dispatch(request, *args, **kwargs)
    
    def get(self, request):
        """
        Handle GET request for product search
        URL: /api/search/?query=product_name&max_results=10
        """
        query = request.GET.get('query', '').strip()
        max_results = int(request.GET.get('max_results', 10))
        
        if not query:
            return JsonResponse({
                'error': 'Query parameter is required',
                'status': 'error'
            }, status=400)
        
        return self.search_products(query, max_results)
    
    def post(self, request):
        """
        Handle POST request for product search
        Body: {"query": "product_name", "max_results": 10}
        """
        try:
            data = json.loads(request.body)
            query = data.get('query', '').strip()
            max_results = int(data.get('max_results', 10))
            
            if not query:
                return JsonResponse({
                    'error': 'Query is required',
                    'status': 'error'
                }, status=400)
            
            return self.search_products(query, max_results)
            
        except json.JSONDecodeError:
            return JsonResponse({
                'error': 'Invalid JSON in request body',
                'status': 'error'
            }, status=400)
        except Exception as e:
            return JsonResponse({
                'error': f'Error processing request: {str(e)}',
                'status': 'error'
            }, status=500)
    
    def search_products(self, query, max_results):
        """
        Search for products with caching for optimization
        """
        start_time = time.time()
        
        # Create cache key
        cache_key = self.create_cache_key(query, max_results)
        
        # Try to get from cache first
        cached_result = cache.get(cache_key)
        if cached_result:
            return JsonResponse({
                'status': 'success',
                'query': query,
                'results': cached_result,
                'count': len(cached_result),
                'cached': True,
                'response_time': f"{time.time() - start_time:.2f}s"
            })
        
        # If not in cache, scrape the data
        try:
            # Run async function in sync context
            scraper = ProductScraper()
            products = asyncio.run(scraper.search_products(query, max_results))
            
            # Cache the results for 5 minutes
            cache.set(cache_key, products, 300)
            
            end_time = time.time()
            
            return JsonResponse({
                'status': 'success',
                'query': query,
                'results': products,
                'count': len(products),
                'cached': False,
                'response_time': f"{end_time - start_time:.2f}s"
            })
            
        except Exception as e:
            return JsonResponse({
                'error': f'Error scraping products: {str(e)}',
                'status': 'error',
                'response_time': f"{time.time() - start_time:.2f}s"
            }, status=500)
    
    def create_cache_key(self, query, max_results):
        """
        Create a unique cache key for the query
        """
        key_string = f"products_{query}_{max_results}"
        return hashlib.md5(key_string.encode()).hexdigest()

@csrf_exempt
@require_http_methods(["GET"])
def health_check(request):
    """
    Simple health check endpoint
    """
    return JsonResponse({
        'status': 'healthy',
        'message': 'Smart Shopping API is running',
        'timestamp': time.time()
    })

@csrf_exempt
@require_http_methods(["GET"])
def api_info(request):
    """
    API information endpoint
    """
    return JsonResponse({
        'name': 'Smart Shopping API',
        'version': '1.0.0',
        'endpoints': {
            'search': {
                'url': '/api/search/',
                'methods': ['GET', 'POST'],
                'description': 'Search for products',
                'parameters': {
                    'query': 'Product name to search for (required)',
                    'max_results': 'Maximum number of results (optional, default: 10)'
                }
            },
            'health': {
                'url': '/api/health/',
                'methods': ['GET'],
                'description': 'Health check endpoint'
            }
        },
        'examples': {
            'GET': '/api/search/?query=365 WholeFoods Peanut Butter&max_results=5',
            'POST': {
                'url': '/api/search/',
                'body': {
                    'query': '365 WholeFoods Peanut Butter',
                    'max_results': 5
                }
            }
        }
    })