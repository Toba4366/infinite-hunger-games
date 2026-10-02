# `test_evolution_fixes.py`

**Source:** [tests/test_evolution_fixes.py](../../tests/test_evolution_fixes.py)
**Tests:** [../training/neat.md](../training/neat.md) (`NeatTrainer.speciate`, `_voting_jobs`, `_round_seeds`, `NeatTrainerConfig.common_seeds`), [../training/genetic.md](../training/genetic.md) (`GeneticTrainer._round_seeds`, `TrainingConfig.common_seeds`), [../brain/neat.md](../brain/neat.md) (`NeatGenome.distance`, `mutate`)

## Purpose

Experiment 4 ran five evolutionary runs of 8,150 generations and learned nothing from them, and two of the reasons were in the code rather than in the problem. NEAT's compatibility threshold stepped down by 0.3 to a floor of 0.5, which sat above every distance an 816-connection population ever has, so every run counted one species and no new structure was ever protected. And both evolutionary trainers drew a fresh seed for every genome's every game, so selection compared genomes on different maps and different opponents, map luck included. These tests pin the two fixes: a threshold that adapts by a factor and settles at the target, and round seeds drawn once per generation.

## Concepts you need

**Compatibility distance.** NEAT measures how different two genomes are from their excess and disjoint genes (structure one has and the other lacks) divided by the genome size, plus the mean weight difference of the genes they share. For genomes of several hundred connections the structural terms are small fractions, and the whole distance lives between about 0.05 and 0.3.

**Speciation and the threshold.** Genomes closer than the threshold to a species' representative join it; the rest found new species. The threshold moves each generation toward a target species count. A multiplicative move can reach any scale; an additive move with a floor cannot go below the floor.

**Common random numbers.** When two things are compared on the same random draws, the difference between them is theirs alone. Playing every genome on the same maps and opponents in a generation makes a fitness difference a genome difference.

## Walkthrough

### `_mutate_population(trainer, families, rounds)`

Builds a population with structure, as generations of reproduction would: `families` ancestors, each mutated `rounds` times, then every genome in the population replaced by a lightly mutated copy of its family's ancestor. Within a family distances come out near 0.08, across families near 0.25.

### `test_speciation_finds_more_than_one_species_on_a_full_interface()`

Forty-eight full-interface genomes in four families, every fitness set to zero so speciation has numbers to read, then `speciate()` eighty times on the same population. The threshold starts at 3.0 and falls by a tenth a generation; around the thirtieth call it passes the between-family distance and the four families separate; by the fiftieth it has settled at the target of eight species and stays there. The test asserts more than one species at the end, a threshold below the old floor of 0.5, and above zero.

### `test_neat_draws_the_same_seeds_for_every_genome_by_default()`

Four genomes, two rounds. `_voting_jobs` returns eight jobs whose owners read 0, 0, 1, 1, 2, 2, 3, 3, and the seed in each job's fifth slot repeats for every genome: the same two seeds four times, and the two are different from each other. With `common_seeds=False` the eight seeds are all different, which is what every run before 0.10.0 did.

### `test_genetic_algorithm_draws_the_same_seeds_for_every_genome_by_default()`

The genetic algorithm's `_round_seeds` is read twice from the same generator state and gives the same two seeds, then one generation runs and the hunt, kill and loot lists are filled as before, three genomes by two rounds.

## Gotchas

- **Speciation is tested on a frozen population.** Real runs reproduce between calls, which changes the distances every generation; the test holds the population still so the threshold's own behaviour is what is measured.
- **The settle point depends on the family structure.** Four families of twelve settle at eight species because the threshold ends below the within-family distance for some pairs; a different seed could settle at a different count above one, which is why the test asserts more than one and not exactly eight.
- **The genetic algorithm's jobs are built inline**, so its test reads the seed helper rather than the job list.
