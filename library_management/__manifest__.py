################################################################################
{
    'name': 'Library Management',
    'version': '16.0.0.1',
    'category': 'Libary Management',
    'summary': """
                    Library Profile
                """,
    'description': """
                    Module Library Management
                """,
    'author': 'asopsource',
    'depends': ['base','mail'],
    'data': [
            'security/ir.model.access.csv',
            'data/data_books.xml',
            'views/library_book_views.xml',

    ],
    'installable': True,
    'auto_install': False,
    'application': True,
    'license': 'OPL-1',
}

