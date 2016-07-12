# coding=utf-8
from Products.Five.browser import BrowserView
from plone import api
from zope.component import getUtility
from zope.component.interfaces import ComponentLookupError
from zope.schema.interfaces import IVocabularyFactory
from quaive.app.taxonomy import _

import logging

log = logging.getLogger(__name__)


class DocumentBrowserView(BrowserView):

    def __call__(self):
        self.term_id = self.request.get('term-id')
        self.vocabulary_name = self.request.get('vocabulary', 'taxonomy')
        try:
            factory = getUtility(IVocabularyFactory, self.vocabulary_name)
            self.vocabulary = factory(self.context)
        except ComponentLookupError:
            self.vocabulary = None
        return self.index()

    def terms(self):
        if not self.term_id:
            return self.vocabulary
        elif self.term_id in self.vocabulary:
            term = self.vocabulary.getTerm(self.term_id)
            try:
                return self.vocabulary[term]
            except KeyError:
                []

    def items(self):
        pc = api.portal.get_tool('portal_catalog')
        return pc.searchResults({
            self.vocabulary_name: self.term_id
        })

    def breadcrumb(self):
        app_url = self.context.absolute_url() + '/@@app-document-browser'
        if not self.term_id:
            return None
        else:
            term_path = self.vocabulary.getTermPath(self.term_id)
            if len(term_path) < 2:
                # A top level term
                return {'url': app_url, 'title': _(u'Document browser')}
            else:
                parent_term = term_path[-2]
                return {
                    'url': app_url + '?term-id=' + parent_term,
                    'title': parent_term,
                }

    def current_term(self):
        if self.term_id and self.term_id in self.vocabulary:
            return self.vocabulary.getTerm(self.term_id)
