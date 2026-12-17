"""Search quality checks. Each sends one query to the engines it names."""
import urllib.parse
import urllib.request
from lxml import html


def search(**params):
    url = 'http://127.0.0.1:8080/search?' + urllib.parse.urlencode(params)
    body = urllib.request.urlopen(url, timeout=25).read()
    dom = html.fromstring(body)
    return dom.xpath('//article[contains(@class,"result")]')


def links(results):
    return [r.xpath('string(.//h3/a/@href)') for r in results]


results = search(q='chinese character count', language='en-SG', safesearch=0)
assert len(results) >= 4, 'Default search returned fewer than four results'
urls = [url.lower() for url in links(results)[:2]]
assert any('char' in url and 'count' in url for url in urls), (
    'No character-counting tool in the first two results: ' + repr(urls)
)
print('Regional character-count search passed')

results = search(q='docker compose healthcheck', language='en', safesearch=0, engines='s1search')
assert len(results) >= 4, 'System1 returned fewer than four results'
assert any('docs.docker.com/reference/compose-file/services' in url for url in links(results)[:4]), (
    'Docker reference missing from the System1 top four'
)
print('System1 search passed')
