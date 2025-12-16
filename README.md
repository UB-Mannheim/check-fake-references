# Check Fake References

This python script check references for being fake. There will be no definite answer,
but a list of failed/passed checks, which should help the evaluation of anyone
doing this manually.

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
