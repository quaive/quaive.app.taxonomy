# coding=utf-8
from AccessControl.unauthorized import Unauthorized
from ploneintranet.layout.adapters.app_tiles import BaseTile
from quaive.app.taxonomy import _


class TaxonomyTile(BaseTile):
    key = 'document-browser'
    title = _('document_browser', 'Document Browser')
    path = '@@app-document-browser?vocabulary=taxonomy'
    view_path = '@@app-document-browser'
    position = 80
    modal = ''

    @property
    def disabled(self):
        ''' Check if the user can see the view.

        If he can the tile will be enabled
        '''
        try:
            self.context.restrictedTraverse(self.view_path)
        except (Unauthorized, AttributeError):
            return 'disabled'
        return ''

    @property
    def not_found(self):
        try:
            self.context.restrictedTraverse(self.view_path)
        except (Unauthorized, AttributeError):
            return 'disabled'
        return ''
