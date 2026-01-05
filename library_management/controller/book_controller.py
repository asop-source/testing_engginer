import json
import logging
from odoo import http
from odoo.http import request
import secrets
import hashlib
import time
import json as json_lib


_logger = logging.getLogger(__name__)

# In-memory token store (for demo, in production use database)
# Format: {token: {'uid': uid, 'db': db, 'created': timestamp}}
TOKEN_STORE = {}


class LibraryBooks(http.Controller):

    # ==================== HELPER METHODS ====================
    
    def _success_response(self, data):
        """Generate success response"""
        return {
            'success': True,
            'data': data
        }
    
    def _error_response(self, message, code=400):
        """Generate error response"""
        return {
            'success': False,
            'error': {
                'message': message,
                'code': code
            }
        }
    
    def _generate_token(self, user, db):
        """Generate token and store it"""
        token = secrets.token_urlsafe(32)
        TOKEN_STORE[token] = {
            'uid': user.id,
            'db': db,
            'created': time.time()
        }
        _logger.info(f"Token generated for user {user.id}: {token[:10]}...")
        return token
    
    def _verify_token(self, token, db):
        """Verify token and return uid if valid"""
        if token not in TOKEN_STORE:
            return None
        
        token_data = TOKEN_STORE[token]
        if token_data['db'] != db:
            return None
        
        # Token valid for 24 hours
        if time.time() - token_data['created'] > 86400:
            del TOKEN_STORE[token]
            return None
        
        return token_data['uid']
    
    def _authenticate_token(self):
        """Extract and verify token from request"""
        # Get token from Authorization header or params
        auth_header = request.httprequest.headers.get('Authorization', '')
        token = None
        
        if auth_header.startswith('Bearer '):
            token = auth_header[7:]
        else:
            # Try to get from params
            token = request.params.get('token')
        
        if not token:
            return None, self._error_response('Token required', 401)
        
        # Get database from params or env
        db = request.params.get('db') or request.db
        
        uid = self._verify_token(token, db)
        if not uid:
            return None, self._error_response('Invalid or expired token', 401)
        
        return uid, None
    
    
    @http.route('/api/login', type='http', auth="public", methods=['POST'], csrf=False, save_session=False)
    def mobile_login(self):
        """
        API 1: Login untuk Mobile App
        Menggunakan type='http' karena Odoo 17.0 awal memiliki bug dengan type='json'
        
        Supports both JSON and form-urlencoded payloads.
        """
        try:            
            # Initialize variables
            db = None
            login = None
            password = None
            req_id = None
            
            # Try parsing JSON first
            raw_body = request.httprequest.data.decode('utf-8') or ''
            if raw_body:
                try:
                    data = json_lib.loads(raw_body)
                    req_id = data.get('id', 1)
                    params = data.get('params', {})
                    
                    db = params.get('db')
                    login = params.get('login')
                    password = params.get('password')
                    
                    # Support JSON-RPC service/method/args format
                    if not (db and login and password) and params.get('service') == 'common' and params.get('method') == 'authenticate':
                        args = params.get('args') or []
                        if len(args) >= 3:
                            db = args[0]
                            login = args[1]
                            password = args[2]
                except (json_lib.JSONDecodeError, ValueError):
                    # Not JSON, fallback to form/query
                    pass
            
            # Fallback: support form-urlencoded and querystring
            if not db:
                db = request.params.get('db')
            if not login:
                login = request.params.get('login') or request.params.get('username')
            if not password:
                password = request.params.get('password') or request.params.get('passwd')
            
            if not req_id:
                req_id = request.params.get('id', 1)

            _logger.info(f"Login attempt: db={db}, login={login}")
            
            if not login or not password:
                resp_data = json.dumps({
                    'jsonrpc': '2.0',
                    'id': req_id,
                    'result': self._error_response('Login and password are required', 400)
                })
                return request.make_response(resp_data, headers=[('Content-Type', 'application/json')])
            
            if not db:
                resp_data = json.dumps({
                    'jsonrpc': '2.0',
                    'id': req_id,
                    'result': self._error_response('Database name required', 400)
                })
                return request.make_response(resp_data, headers=[('Content-Type', 'application/json')])
        except Exception as e:
            _logger.error(f"Login error: {str(e)}")
            resp_data = json.dumps({
                'jsonrpc': '2.0',
                'id': req_id,
                'result': self._error_response('Internal server error', 500)
            })
            return request.make_response(resp_data, headers=[('Content-Type', 'application/json')])


    @http.route('/api/books', type='json', auth="login", methods=['GET'], csrf=False, save_session=False)
    def get_books(self, **params):
        """
        API 2: Mendapatkan daftar buku
        """
        uid, error_resp = self._authenticate_token()
        if error_resp:
            return error_resp
        
        # Fetch books
        Book = request.env['library.book'].sudo().with_user(uid)
        books = Book.search([])
        
        book_list = []
        for book in books:
            book_list.append({
                'id': book.id,
                'title': book.name,
                'author': book.author_id.name,
                'price': book.price,
                'isbn': book.isbn,
                'publication_year': book.publication_year,
            })
        
        return self._success_response(book_list)