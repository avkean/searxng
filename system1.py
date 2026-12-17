import json
from time import monotonic
from urllib.parse import urlencode

from searx.exceptions import SearxEngineResponseException
from searx.network import get
from searx.result_types import EngineResults
from searx.utils import extr, html_to_text

categories = ['general']
paging = True
base_url = 'https://search.metacrawler.com'
fallback_url = 'https://search.answers.com'
retry_at = 0


def request(query, params):
    params['fallback'] = monotonic() < retry_at
    host = fallback_url if params['fallback'] else base_url
    params['suffix'] = '/?' + urlencode({'q': query, 'page': params['pageno']})
    params['url'] = host + params['suffix']
    params['raise_for_httperror'] = False


def google_results(resp):
    if resp.status_code != 200:
        return None
    try:
        data = json.loads(extr(resp.text, 'response: ', ' };'))
        for region in data['search']['regions']:
            if region['name'] != 'mainline':
                continue
            for group in region['groups']:
                if group['result_type'] == 'web' and group['backend'] == 'google':
                    return group['results']
        return []
    except (ValueError, KeyError, TypeError):
        return None


def response(resp):
    global retry_at
    params = resp.search_params
    rows = google_results(resp)
    if not params['fallback'] and (rows is None or (not rows and params['pageno'] == 1)):
        if rows is None:
            retry_at = monotonic() + 300
        rows = google_results(get(fallback_url + params['suffix']))
    if rows is None:
        raise SearxEngineResponseException('No Google results block from System1')

    results = EngineResults()
    for row in rows:
        results.add(results.types.MainResult(
            url=row.get('url') or row['clickUrl'],
            title=html_to_text(row['title']),
            content=html_to_text(row['description']),
        ))
    return results
