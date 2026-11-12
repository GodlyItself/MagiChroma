# MAGICHROMA
## BY GODLYITSELF

## EXPERIMENTAL ADDITON : `expressions.py` AND ABSTRACTION OF `parser.py`
If you've read the code, then you know its like duct taped atp. Mainly expressions need an overhaul. So I used ChatGPT to generate me a new `parse_expression`. 2 things occured, 1<sup>st</sup> that it's like ~300 lines and 2<sup>nd</sup> that it had lots of functions which I dont have, like for lists and sets and dicts and what not. So, I took commonly used helper functions of `parser.py` to new `utils_parser.py` and imported everything manually to both files. The main support will continue for both, I'll probably make a branch for new expressions function, then finally merge it.