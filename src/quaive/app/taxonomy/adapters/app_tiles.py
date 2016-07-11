# coding=utf-8
from AccessControl.unauthorized import Unauthorized
from ploneintranet.layout.adapters.app_tiles import BaseTile
from quaive.app.taxonomy import _


class TaxonomyTile(BaseTile):
    key = 'document-browser'
    title = _('document_browser', 'Document Browser')
    path = '@@document-browser'
    position = 80
    modal = ''

    @property
    def disabled(self):
        ''' Check if the user can see the view.

        If he can the tile will be enabled
        '''
        try:
            self.context.restrictedTraverse(self.path)
        except Unauthorized:
            return 'disabled'
        return ''
