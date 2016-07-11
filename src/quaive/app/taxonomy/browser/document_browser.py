# coding=utf-8
# from plone import api
# from plone.memoize.view import memoize
from Products.Five.browser import BrowserView
# from ploneintranet.core import ploneintranetCoreMessageFactory as _
from zope.component import getUtility
from zope.schema.interfaces import IVocabularyFactory

import logging

log = logging.getLogger(__name__)


class DocumentBrowserView(BrowserView):
    ''' This is the base view for the document browser
    '''
    def __call__(self):
        ''' '''
        vocabulary_name = self.request.get('vocabulary', 'taxonomy')
        factory = getUtility(IVocabularyFactory, vocabulary_name)
        if not factory:
            self.vocabulary = None
        self.vocabulary = factory(None)
