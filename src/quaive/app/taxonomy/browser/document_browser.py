# coding=utf-8
from Products.Five.browser import BrowserView
from zope.component import getUtility
from zope.component.interfaces import ComponentLookupError
from zope.schema.interfaces import IVocabularyFactory

import logging

log = logging.getLogger(__name__)


class DocumentBrowserView(BrowserView):
    ''' This is the base view for the document browser
    '''
    def __call__(self):
        ''' '''
        vocabulary_name = self.request.get('vocabulary', 'taxonomy')
        try:
            factory = getUtility(IVocabularyFactory, vocabulary_name)
            self.vocabulary = factory(None)
        except ComponentLookupError:
            self.vocabulary = None
        return self.index()
