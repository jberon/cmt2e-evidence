"""Write the answers to bigger questions into summaries/, and their charts into summaries/figures/. Run after make_summaries.py.

ANSWERS.md        the questions, each with its answer in a few sentences
OVER_TIME.md      which test results are worse in people who have had the disease for longer (answer_over_time.py)
HELP_WALKING.md   when people start to need help walking (answer_walking.py)
HOW_MANY.md       how many people may have CMT2E (answer_how_many.py)
ONE_COPY.md       whether one copy of the gene that is cut short causes the disease (answer_one_copy.py)
TRIED.md          what has been tried as a treatment, and what came of it (answer_tried.py)
BASELINE.md       for each measure that a study would use, who has a published value (answer_baseline.py)
NAMES.md          under which names these people are described, and what a search finds (answer_names.py)
OWN_CHART.md      make your own chart, with short answers to common questions (answer_chart.py)

What the methods have in common stands in answering.py.
"""
import functools, os
from answer_baseline import baseline_chart, baseline_page
from answer_chart import own_chart_page, own_chart_picture
from answer_how_many import how_many_chart, how_many_page
from answer_names import names_chart, names_page
from answer_one_copy import one_copy_chart, one_copy_page
from answer_over_time import over_time_chart, over_time_page
from answer_tried import tried_chart, tried_page
from answer_walking import walking_chart, walking_page
from answering import made
from common import ROOT, save
from make_summaries import WARNING

QUESTIONS = {'BASELINE.md': functools.cache(baseline_page), 'OVER_TIME.md': functools.cache(over_time_page), 'HELP_WALKING.md': functools.cache(walking_page), 'HOW_MANY.md': functools.cache(how_many_page), 'TRIED.md': functools.cache(tried_page), 'ONE_COPY.md': functools.cache(one_copy_page), 'NAMES.md': functools.cache(names_page), 'OWN_CHART.md': functools.cache(own_chart_page)}
FIGURES = {'baseline': baseline_chart, 'over-time': over_time_chart, 'help-walking': walking_chart, 'how-many': how_many_chart, 'tried': tried_chart, 'one-copy': one_copy_chart, 'names': names_chart, 'chart': own_chart_picture}


def answers_page():
    """Each question with the first paragraph of its page."""
    asked = [line for name, page in QUESTIONS.items() for lines in [page()] for line in (f"## [{lines[0].removeprefix('# ')}]({name})", '', lines[2], '')]
    return ['# Answers from the data', '', 'Questions that matter for research on CMT2E, answered from the people in these papers. Each answer says how sure it is and what could be done with it.', '', WARNING, '', *asked, made('make_answers.py')]


PAGES = {'ANSWERS.md': answers_page, **QUESTIONS}


def build(): return {name: '\n'.join(page()).rstrip('\n') + '\n' for name, page in PAGES.items()}
def charts(): return {name + '.svg': draw() for name, draw in FIGURES.items()}


if __name__ == '__main__':
    for name, text in build().items(): save('summaries/' + name, text.split('\n')); print(f"summaries/{name}: {text.count(chr(10))} lines")
    for name, drawing in charts().items():
        with open(os.path.join(ROOT, 'summaries', 'figures', name), 'w', encoding='utf-8') as f: f.write(drawing)
