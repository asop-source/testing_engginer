# -*- coding: utf-8 -*-
from odoo import models, fields, api


class LibraryBook(models.Model):
    _name = 'library.book'
    _description = 'Library Book'
    _inherit = ['mail.thread']

    name = fields.Char(string='Title')
    author_id = fields.Many2one('library.author', string='Author', required=True)
    price = fields.Float(string='Price')
    isbn = fields.Char(string='ISBN')
    publication_year = fields.Integer(string='Publication Year')

    _sql_constraints = [
    ('name_unique', 'CHECK(price >= 0)', 'The price must be non-negative!'),   
    ]


class LibraryAuthor(models.Model):
    _name = 'library.author'
    _description = 'Library Author'
    _inherit = ['mail.thread']


    name = fields.Char(string='Author Name')
    total_books = fields.Integer(string='Total Books')

    def update_total_books(self):
        for author in self:
            sql = "SELECT COUNT(*) FROM library_book WHERE author_id = %s"
            self.env.cr.execute(sql, (author.id,))
            result = self.env.cr.fetchone()
            author.total_books = result[0] if result else 0
            author.message_post(body=f'Total books updated to {author.total_books}')
            
