import pathlib
import re

from simplepybtex.database import parse_string
from pydictionaria.preprocess_lib import marker_fallback_sense
from pydictionaria.dataset import Dataset as BaseDataset


def preprocess(entry):
    return marker_fallback_sense(entry, 'de', 'ge')


def _remove_inline_markers(val):
    if isinstance(val, str):
        val = re.sub(r'\|fn\{([^}]+)\}', r'‹\1›', val)
        val = re.sub(r'\|\w+\{([^}]+)\}', r'\1', val)
    return val


def remove_inline_markers(val):
    if isinstance(val, list):
        return list(map(_remove_inline_markers, val))
    return _remove_inline_markers(val)


class Dataset(BaseDataset):
    dir = pathlib.Path(__file__).parent
    id = "wersing"

    def cmd_makecldf(self, args):
        with self.cldf_log() as cldf_log:
            tables = self.process_sfm(self.get_sfm(preprocessor=preprocess), cldf_log)
            tables.media = list(self.media_catalog.iter_media_rows(self.md.language.id))
            tables.apply(remove_inline_markers)

            self.make_schema(args.writer.cldf, tables)

            tables.ensure_required_columns(args.writer.cldf, cldf_log)
            tables.remove_senseless_entries(cldf_log)

        self.add_properties(args.writer.cldf)
        args.writer.cldf.add_sources(parse_string(self.raw_dir.read('sources.bib'), 'bibtex'))
        args.writer.objects['LanguageTable'] = [self.md.language_row()]
        tables.write(args.writer)
