"""Features: one file per thing the clone can do, each a self-contained node.

Every feature file builds one Feature (see base.py) that says:
  - where it shows up: on the climate entity, or as its own entity on the
    clone device (a switch or number)
  - detect(facts): does the source device offer it right now?
  - show(facts, settings, so_far): the CloneState fields (or extra value) it owns
  - writers: the command kinds it handles and how, as planned service calls

pipeline.py holds the list. The clone inherits every feature the source
offers; Configure can leave any of them out.
"""
