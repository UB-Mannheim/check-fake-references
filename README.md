# Check Fake References

This python script check references for being fake. There will be no definite answer,
but a list of failed/passed checks, which should help the evaluation of anyone
doing this manually.

## Example output

```bash
OpenAlex: Found 1 exact title matches (overall 1 search results) https://api.openalex.org/works?filter=title.search:A+systematic+literature+review+of+machine+learning+methods+applied+to+predictive+maintenance&per-page=200
     ✓ 1 match also the type
     ✓ 1 matches the same year +-1. 2019 vs. [2019]
     ×× Found 0 of the 6 bibtex authors resp. 0 of the 6 openalex authors. ['Tiago P Carvalho', 'Faérson A A M N Soares', 'Rafael Vita', 'Rafael P Francisco', 'Júlio P Basto', 'Sérgio G Alcala'] vs. ['Thyago P. Carvalho', 'Fabrízzio A. A. M. N. Soares', 'Roberto Vita', 'Roberto da P. Francisco', 'João P. Basto', 'Symone G. S. Alcalá']
        https://openalex.org/W2972137370
ZDB: ? Found 0 exact matches (overall 3 search results) for the journal name Computers and Industrial Engineering
GoogleScholar search manually: https://scholar.google.com/scholar?q=Carvalho%2C+Tiago+P%2C+Soares%2C+Fa%C3%A9rson+A+A+M+N%2C+Vita%2C+Rafael%2C+Francisco%2C+Rafael+P%2C+Basto%2C+J%C3%BAlio+P%2C+Alcala%2C+S%C3%A9rgio+G.+A+systematic+literature+review+of+machine+learning+methods+applied+to+predictive+maintenance.+2019
```

## Usage

1. Install the necessary python packages, see `requirements.txt`
(make sure that you install a bibtexparser v2)
2. Open `check.py` in your code editor
3. Adapt the `file_name` variable there to point to your bibtex file with the references
4. Run it

The output will be written directly on the terminal.

### Plain-text references

If you have your references in plain-text instead, then we suggest you to use the
excellent [anystyle](https://anystyle.io/) tool to quickly create a BibTeX file from it.
Please make sure first that no newlines are within the same references, e.g. as you
copied the text from a PDF file.

## License

This is open source software and can be used free under the MIT License.
See [LICENSE](LICENSE) for details.
