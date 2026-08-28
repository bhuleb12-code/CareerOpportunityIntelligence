import json
from pathlib import Path

from models.search import SearchRequest


class SourceManager:
    """Selects relevant job sources for a SearchRequest."""

    def __init__(self, config_path='config/job_sources.json'):
        self.config_path = Path(config_path)
        data = json.loads(self.config_path.read_text(encoding='utf-8'))
        self.sources = [s for s in data['sources'] if s.get('enabled', True)]

    def relevant_sources(self, request: SearchRequest):
        location_text = (request.location or '').lower()
        country_text = (request.country or '').lower()
        results = []

        european_countries = {
            'germany','france','netherlands','belgium','spain','italy','ireland',
            'portugal','sweden','norway','denmark','finland','switzerland',
            'austria','poland','czech republic','czechia','luxembourg'
        }

        for source in self.sources:
            region = source.get('region', '').lower()

            if region == 'global':
                results.append(source)
            elif country_text and country_text == region:
                results.append(source)
            elif region in country_text or region in location_text:
                results.append(source)
            elif region == 'europe' and country_text in european_countries:
                results.append(source)

        return results
