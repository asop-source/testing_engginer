from odoo.tests.common import TransactionCase, at_install, post_install

@at_install(False)
@post_install(True)

class LibraryBooks(TransactionCase):

    def setUp(self):
        super(LibraryBooks, self).setUp()
        # Setup necessary data before each test
        self.user_model = self.env['res.users']
        self.test_user = self.user_model.create({
            'name': 'Test User',
            'login': 'test_user',
            'email': 'test_user@example.com',
        })

    def test_create_book(self):
        """Test the creation of a library book."""
        book_model = self.env['library.book']
        new_book = book_model.create({
            'name': 'The Great Gatsby',
            'author': 'F. Scott Fitzgerald',
            'publisher': 'Scribner',
            'price': 10.99,
            'isbn': '9780743273565',
        })
        self.assertEqual(new_book.name, 'Name The Great Gatsby')
