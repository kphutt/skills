The plan treats every number between the first and last number of a range as part of the property. Under Australian odd/even numbering, numbers such as 104 and 106 are across the street from a 103-107 property, so a search on this field would give the wrong property. The project later found that the field was written in a place the search never looked, so this field never caused it. The design was still wrong.

The project's own words later: https://github.com/mountain-pass/addressr/blob/9eec5fbfec57891f1b948b5cb747ce9efc68a6cb/docs/decisions/028-range-number-endpoint-only.proposed.md

> under Australian addressing convention `104` is typically on the **opposite side of the street** — not part of the 103-107 property.

Where it could be seen that day: For each range document, populate with one fully-expanded address string per in-range number up to a **span cap of 20**.

Public fact it needs: https://www.qld.gov.au/environment/land/title/addressing/how-determined (page last updated 2019-03-19: odd numbers on the left, even on the right; the national standard is AS/NZS 4819:2011)
