# `test_extensions.py`

**Source:** [tests/test_extensions.py](../../tests/test_extensions.py)
**Tests:** [extensions.py](../extensions.md)

## Purpose

Checks the v2 flag container and the family generators: flags default off, `to_dict` leaves `extensions` out while off, flags round-trip, prerequisites and unknown names are refused, family streams are reproducible and independent of draw order, and drawing from them never moves `Game.rng`.

## What each test shows

- `test_every_flag_defaults_off`: no family on in a fresh container or configuration.
- `test_v1_config_dict_has_no_extensions_key_and_old_dicts_load`: the v1 dictionary is unchanged.
- `test_flags_round_trip_through_a_dictionary`: a flag on survives `to_dict` and `from_dict`.
- `test_missing_prerequisites_are_refused_and_unknown_names_too`: the `ValueError` cases and one accepted combination.
- `test_family_generators_are_reproducible_and_independent_of_each_other`: same seed and name give the same numbers whatever the order.
- `test_family_generators_never_touch_game_rng`: the state of `Game.rng` is identical before and after drawing from every family.
- `test_overrides_reach_extension_fields_while_the_key_is_left_out`: `extensions.*` works in the trainers', orchestrator's and command line's override paths.
- `test_flag_text_is_parsed_strictly`: "false" is off; other values are refused.
- `test_a_config_pickled_without_extensions_loads_as_all_off`: an old checkpoint's config loads.

## Gotchas

The tests compare generator states as JSON text of `bit_generator.state`.
