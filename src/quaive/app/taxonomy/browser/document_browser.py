# coding=utf-8
from collective.auditlog.db import getSession
from collective.auditlog.models import LogEntry
from datetime import datetime
from datetime import timedelta
from plone import api
from plone.memoize.view import memoize
from plone.uuid.interfaces import IUUID
from Products.Five.browser import BrowserView
from plone.app.event.base import default_timezone
from ploneintranet.core import ploneintranetCoreMessageFactory as _
from sqlalchemy.sql import or_
from urllib import urlencode

import logging
import pytz

log = logging.getLogger(__name__)


class DocumentBrowserView(BrowserView):
    ''' This is the base view for the document browser
    '''
