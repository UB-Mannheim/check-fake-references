import bibtexparser
import requests

from scholarly import scholarly, ProxyGenerator
from pyalex import Works, config as pyalexconfig
from bibtexparser.middlewares.fieldkeys import NormalizeFieldKeys


# pyalax settings
# documentation: # https://github.com/J535D165/pyalex
pyalexconfig.email = "mail@example.com"

# Use proxies for GoogleScholar requests
# (needs httpx < 28, see https://github.com/scholarly-python-package/scholarly/issues/561)
# HOWEVER currently every proxied request is so far blocked by Google Scholar; thus maybe try without...
# pg = ProxyGenerator()
# pg.FreeProxies()
# scholarly.use_proxy(pg)

class colors: # You may need to change color settings
    RED = '\033[31m'
    ENDC = '\033[m'
    GREEN = '\033[32m'
    YELLOW = '\033[33m'
    BLUE = '\033[34m'

file_name = "references.bib"

def search_gs(search_query):
    '''
    Parameters:
        search_query : str
            Query string which is searched in Google Scholar
    Returns:
        collected_result : list of collected results up to the maximum
    '''
    # It is enough for us to distinguish cases with 0, 1 or multiple results.
    MAX_RESULTS = 2
    try:
        search_results = scholarly.search_pubs(search_query)
    except:
        print("Cannot fetch from Google Scholar")
        return None
    count = 0
    collected_results = []
    for result in search_results:
        count += 1
        collected_results.append(result)
        if count >= MAX_RESULTS:
            break
    #print(count)
    if count == 0:
        print("Google Scholar: Found 0 result.")
    else:
        if count == 1:
            print("Google Scholar: Found exactly 1 one result.")
        else:
            print("Google Scholar: Found multiple results.")
    return collected_results


def search_gb(authors, title, year):
    # search in Google Books API
    search_query = year + " inauthor:" + authors + " intitle:" + title
    param = {"q": search_query}
    queryString = requests.compat.urlencode(param)
    #print("................queryString", queryString)
    gb_base_url = "https://www.googleapis.com/books/v1/volumes?"
    url = gb_base_url + queryString
    response = requests.get(url)
    if response.status_code != 200:
        print("ERROR requesting Google Books API", url)
        return
        
    data = response.json()
    #print(data)
    totalItems = data["totalItems"]
    print("Google Books: Found", totalItems, "matches for the combination title, year, authors -", url)
    if totalItems > 0:
        items = data["items"]
        # check title
        items_matching_title = [item for item in items if normalize(item["volumeInfo"]["title"]).lower() == normalize(title).lower()]
        if len(items_matching_title) > 0:
            print(colors.GREEN + "     ✓" + colors.ENDC, len(items_matching_title), "match title exactly")
            items = items_matching_title
        else:
            print(colors.RED + "     ×" + colors.ENDC, "None of them match the title exactly", [item["volumeInfo"]["title"] for item in items])
        # check year
        items_matching_year = [item for item in items if ("publishedDate" in item["volumeInfo"] and abs(int(item["volumeInfo"]["publishedDate"][:4]) - int(year)) <= 1)]
        if len(items_matching_year) > 0:
            print(colors.GREEN + "     ✓" + colors.ENDC, len(items_matching_year), "match year +-1")
            items = items_matching_year
        else:
            print(colors.RED + "     ×" + colors.ENDC, "None of them match the year +-1", [item["volumeInfo"]["publishedDate"] for item in items])
        # check authors
        print(colors.YELLOW + "     ?" + colors.ENDC, "Authors to check manually", authors, "VS.", [item["volumeInfo"]["authors"] for item in items])


def normalize(text):
    text = text.lower()
    punctations = [".", ",", ";", ":", "?", "!", "{", "}"]
    for replacing in punctations:
        text = text.replace(replacing, "")
    #fix spacing problems, e.g. trailing spaces or double spaces
    text = " ".join(text.split())
    return text


def search_openalex(title):
    # some interpunction can be important, e.g. if 2.0 is part of the title
    # but we need to replace "," as this gives an error otherwise
    title = title.replace(",", "").replace("{", "").replace("}", "")
    works = Works().search_filter(title=title)
    total = works.count()
    openalex_url = works.url
    exact_title_matches = []
    for result in works.get(per_page = 200):
        if normalize(result["title"]).lower() == normalize(title).lower():
            exact_title_matches.append(result)
            #print(result["title"])

    print("OpenAlex: Found " + str(len(exact_title_matches)) + " exact title matches (overall " + str(total) + " search results) " + works.url)
    return exact_title_matches
    

def search_zdb(journal_name):
    if "arXiv preprint" in journal_name:
        print("arXiv preprint is not a journal article")
        return
    # https://zeitschriftendatenbank.de/api/tit.jsonld?q=tit%3Djournal%20of%20graph%20theory
    journal_name = journal_name.replace("/", "").replace("(", "").replace(")", "")
    param = {"q": "tit=" + journal_name}
    queryString = requests.compat.urlencode(param)
    url = 'https://zeitschriftendatenbank.de/api/tit.jsonld?' + queryString
    #print(url)
    response = requests.get(url)
    if response.status_code != 200:
        print("ERROR requesting ZDB", url)
        return
        
    data = response.json()

    if "statusCode" in data and data["statusCode"] != 200:
        print("ERROR requesting ZDB: " + data["description"], url)
        return
    exact_matches = []
    nResults = data["totalItems"]
    for record in data["member"]:
        if record:
            # Often in the ZDB several variants of the title, short title are concatenated
            # with a " : " as separator between, e.g. 'Electronic Journal of Graph Theory and Applications : EJGTA'
            title_variants = record["title"].split(" : ")
            title_variants.append(normalize(record["title"]))
            for variant in title_variants:
                if variant.lower() == normalize(journal_name).lower():
                    exact_matches.append(record["title"])
                    break
    if len(exact_matches)>0:
        zdb_status = colors.GREEN + "✓" + colors.ENDC
    elif len(data["member"])>0:
        zdb_status = colors.YELLOW + "?" + colors.ENDC
    else:
        zdb_status = colors.RED + "×" + colors.ENDC
    print("ZDB:", zdb_status, "Found", str(len(exact_matches)), "exact matches (overall", str(len(data["member"])), "search results) for the journal name", journal_name)
    #print("     journal name: " + journal_name)
    #print("     exact machtes: " + ", ".join(exact_matches))
    #print("     overall machtes: " + ", ".join([record["title"] for record in data["member"]]))

def doi_lookup(doi):
    response = requests.get('https://doi.org/' + doi, headers={"Accept": "application/x-bibtex"})
    if response.status_code != 200:
        print("ERROR looking up DOI")
        return
    return response.content


def check_type(openalex_type, openalex_source_types, bibtex_type):
    #print("~~~~~~~~~~~~~~~~~~~", openalex_type, openalex_source_types, bibtex_type)
    match bibtex_type:
        case "book":
            return openalex_type == "book"
        case "inproceedings":
            if "conference" in openalex_source_types:
                return True
        case "inbook" | "incollection":
            return openalex_type == "book-chapter"
        case "article":
            #return openalex_type == "article" or openalex_type == "review"
            return "journal" in openalex_source_types
        case "misc":
            freq_preprint = [1 for t in openalex_source_types if t == "preprint"]
            if openalex_type in ["preprint", "dataset"] or len(freq_preprint) == len(openalex_source_types):
                return True
    #print("     -----type mismatch, really? ", openalex_type, bibtex_type)
    return False


layers = [
    bibtexparser.middlewares.ResolveStringReferencesMiddleware(),
    bibtexparser.middlewares.RemoveEnclosingMiddleware(),
    bibtexparser.middlewares.SeparateCoAuthors()
]
library = bibtexparser.parse_file(file_name, append_middleware=layers)
library = NormalizeFieldKeys().transform(library)
for entry in library.entries:
    print("\n" + entry.key + " [" + entry.entry_type + "]" + "\n==============================")
    # cleaning LaTeX strings
    #if "title" in entry:
    #    entry["title"] = entry["title"].replace("{", "").replace("}", "")
    # DOI lookup
    if "doi" in entry:
        print("DOI found:", "https://doi.org/" + entry["doi"])
        bibtex_from_doi = doi_lookup(entry["doi"])
        if bibtex_from_doi:
            data_from_doi = bibtexparser.parse_string(bibtex_from_doi)
            entry_from_doi = data_from_doi.entries[0]
            for field in entry_from_doi.fields:
                key = field.key.replace("\\n", "")
                key = key.strip()
                value_to_compare = entry.get(key).value if entry.get(key) else None
                if key in ["title", "booktitle", "journal", "year", "volume", "issue", "pages"]:
                    if not value_to_compare:
                        print(colors.BLUE + "     ☠ " + colors.ENDC, key, "missing", field.value)
                    else:
                        # normalize values depending on which key we are looking at
                        if key in ["title", "booktitle", "journal", "publisher"]:
                            original_value = normalize(field.value).lower()
                            value_to_compare = normalize(value_to_compare).lower()
                        elif key in ["year", "volume", "issue"]:
                            try:
                                original_value = int(field.value)
                            except:
                                original_value = -1
                            try:
                                value_to_compare = int(value_to_compare)
                            except:
                                print(colors.BLUE + "     ☠ " + colors.ENDC, key, "not a number", value_to_compare)
                                value_to_compare = -1
                        elif key == "pages":
                            original_value = field.value.replace("\\xe2\\x80\\x93", "-").replace("--", "-").replace("–", "-")
                            value_to_compare = value_to_compare.replace("\\xe2\\x80\\x93", "-").replace("--", "-").replace("–", "-")
                        # comparison
                        if original_value == value_to_compare:
                            print(colors.GREEN + "     ✓" + colors.ENDC, key, "matches:", field.value)
                        else:
                            print(colors.RED + "     ×" + colors.ENDC, key, "differs:", field.value, "=/=", value_to_compare)
                #else:
                #   print("     " + key + ":", field.value, "=?=", value_to_compare)
    # search exact title in OpenAlex
    if "title" in entry:
        results_openalex = search_openalex(entry["title"])
        if len(results_openalex) > 0:
            for result in results_openalex:
                result["source_types"] = []
                for location in result["locations"]:
                    if location["source"]:
                        result["source_types"].append(location["source"]["type"])
            results_openalex_sametype = [result for result in results_openalex if check_type(result["type"], result["source_types"], entry.entry_type)]
            if len(results_openalex_sametype) > 0:
                print(colors.GREEN + "     ✓" + colors.ENDC, len(results_openalex_sametype), "match also the type")
                results_openalex = results_openalex_sametype
            else:
                print(colors.RED + "     ×" + colors.ENDC, "None of them match also the type", [result["type"] for result in results_openalex])
            entry_year = entry.get("year")
            if entry_year:
                results_openalex_sameyear = [result for result in results_openalex if abs(int(entry_year.value) - int(result["publication_year"])) <= 1]
                openalex_years = [result_openalex["publication_year"] for result_openalex in results_openalex]
                #year_diffs = [abs(int(entry_year.value) - int(result_openalex["publication_year"])) for result_openalex in results_openalex]
                if len(results_openalex_sameyear) > 0:
                    print(colors.GREEN + "     ✓" + colors.ENDC, len(results_openalex_sameyear), "matches the same year +-1.", entry_year.value, "vs.", openalex_years)
                    results_openalex = results_openalex_sameyear
                else:
                    print(colors.RED + "     ×" + colors.ENDC, "years are different.", entry_year.value, "vs.", openalex_years)
            entry_authors = entry.get("author")
            if entry_authors:
                openalex_authors = [author["raw_author_name"] for author in results_openalex[0]["authorships"]]
                for i, openalex_author in enumerate(openalex_authors):
                    if ", " in openalex_author:
                        reverse_openalex_author = " ".join(openalex_author.split(", ")[::-1])
                        openalex_authors[i] = reverse_openalex_author
                bibtex_authors = []
                for bibtex_author in entry_authors.value:
                    if ", " in bibtex_author:
                        reverse_bibtex_author = " ".join(bibtex_author.split(", ")[::-1])
                        bibtex_authors.append(reverse_bibtex_author)
                    else:
                        bibtex_authors.append(bibtex_author)
                found_bibtex_authors = 0
                for bibtex_author in bibtex_authors:
                    if bibtex_author in openalex_authors:
                        found_bibtex_authors += 1
                found_openalex_authors = 0
                for openalex_author in openalex_authors:
                    if openalex_author in bibtex_authors:
                        found_openalex_authors += 1
                firstCheck = colors.GREEN + "✓" +colors.ENDC if found_bibtex_authors == len(bibtex_authors) else colors.RED + "×" + colors.ENDC
                secondCheck = colors.GREEN + "✓" +colors.ENDC if found_openalex_authors == len(openalex_authors) else colors.RED + "×" + colors.ENDC
                print("     " + firstCheck + secondCheck + " Found", found_bibtex_authors, "of the", len(bibtex_authors), "bibtex authors resp.", found_openalex_authors, "of the", len(openalex_authors), "openalex authors.", bibtex_authors, "vs.", openalex_authors)
            print("       ", results_openalex[0]["id"])
    else:
        print(colors.BLUE + "☠" + colors.ENDC + "  title is missing")
    # search journal in ZDB
    if "journal" in entry:
        journal_name = entry["journal"]
    elif "journaltitle" in entry:
        journal_name = entry["journaltitle"]
    elif "shortjournal" in entry:
        journal_name = entry["shorttitle"]
    else:
        journal_name = None
    if entry.entry_type == "article":
        if journal_name:
            search_zdb(journal_name)
        else:
            print(colors.BLUE + "☠" + colors.ENDC + "  journal name is missing")
    # search book in GoogleBooks
    if entry.entry_type == "book":
        if "title" in entry and "year" in entry and "author" in entry:
            authors = ", ".join(entry["author"])
            gb_results = search_gb(authors, entry["title"], entry["year"])

    # search title, year, author in Google Scholar
    skip = True
    if not skip and "title" in entry and "year" in entry and "author" in entry:
        search_query = ". ".join([", ".join(entry["author"]), entry["title"], str(entry["year"])])
        gs_results = search_gs(search_query)
        print(len(gs_results))
        if len(gs_results) > 0:
            #gs_result_first = gs_results[0]
            titles = [normalize(result["bib"]["title"]).lower() for result in gs_results]
            if normalize(entry["title"]).lower() in titles:
                print("  ✓", "title match.", entry["title"], "vs.", titles)
            else:
                print("  ×", "title does not match.", entry["title"], "vs.", titles)
            year_diffs = [abs(int(entry["year"]) - int(result["bib"]["pub_year"])) for result in gs_results if result["bib"]["pub_year"] != "NA"]
            if min(year_diffs) <= 1:
                print("  ✓", "year matches +-1.", entry["year"], "vs.", [result["bib"]["pub_year"] for result in gs_results])
            else:
                print("  ×", "years are different.", entry["year"], "vs.", [result["bib"]["pub_year"] for result in gs_results])
            #print(gs_results)
            #print(gs_results[0]['bib'])
            #gs_title = gs_result['bib']['title']
            #gs_year = gs_result['bib']['pub_year']
            #gs_authors = gs_result['bib']['author']
            #gs_puburl = gs_result['pub_url']
            #gs_url = 'https://scholar.google.com' + gs_result['citedby_url'].replace('?cites=', '?cluster=')
            #print(", ".join(gs_authors), gs_title, gs_year)
            #print(gs_puburl, gs_url)
    print("\n")
    #break
    
