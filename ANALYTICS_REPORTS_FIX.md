# Analytics/Reports regression fix
# The previous crash occurred because get_investment_insights() returned
# dictionaries without the 'roi' key when the user had no investments.
# This package now always supplies roi=0 and the templates also use safe
# .get('roi', 0) access.
