import random

# ============================================================
# Default Dataset: 30 items as (weight, value) tuples
# ============================================================
items = [
    (2, 12), (1, 10), (3, 20), (2, 15), (4, 25),
    (5, 30), (7, 42), (6, 35), (3, 18), (2, 14),
    (8, 50), (9, 55), (4, 24), (5, 28), (1, 8),
    (6, 33), (7, 40), (3, 16), (2, 11), (4, 22),
    (10, 60), (9, 52), (5, 29), (6, 34), (2, 13),
    (1, 7),  (8, 48), (7, 39), (3, 19), (4, 23)
]

MAX_WEIGHT = 60
POPULATION_SIZE = 30
MUTATION_RATE = 0.05
GENERATIONS = 50
TOURNAMENT_SIZE = 3


# ============================================================
# 1.1 User Input Option
# ============================================================
def get_user_input():
    """
    Asks the user whether to use the default dataset or provide custom input.
    
    HOW IT WORKS:
    - Prompts for number of items
    - If user types 0, the default 30-item dataset is returned
    - Otherwise, user enters each item's weight and value one by one
    - Also prompts for the knapsack's max weight capacity
    - Finally, asks which selection method to use: roulette or tournament
    
    RETURNS:
        items      : list of (weight, value) tuples
        max_weight : integer capacity of the knapsack
        method     : string, either 'roulette' or 'tournament'
    """
    print("\n=== Knapsack Problem - Genetic Algorithm ===")
    print("Press ENTER to use the default 30-item dataset, or enter the number of items:")
    
    user_n = input("Number of items (0 or ENTER = use default): ").strip()
    
    if user_n == "" or user_n == "0":
        print(f"Using default dataset with {len(items)} items.")
        custom_items = items
        max_w = int(input(f"Enter knapsack capacity (default {MAX_WEIGHT}): ").strip() or MAX_WEIGHT)
    else:
        n = int(user_n)
        custom_items = []
        print(f"Enter weight and value for each of the {n} items:")
        for i in range(n):
            w = int(input(f"  Item {i+1} weight: "))
            v = int(input(f"  Item {i+1} value: "))
            custom_items.append((w, v))
        max_w = int(input("Enter knapsack capacity: "))

    print("\nSelect selection method:")
    print("  1. Roulette Wheel Selection")
    print("  2. Tournament Selection")
    choice = input("Enter 1 or 2 (default 1): ").strip()
    method = "tournament" if choice == "2" else "roulette"
    print(f"Using: {method} selection\n")
    
    return custom_items, max_w, method


# ============================================================
# 1.2 Initialize Population
# ============================================================
def initialize_population(size, num_items):
    """
    Creates the initial population of random binary chromosomes.
    
    HOW IT WORKS:
    - A chromosome is a list of 0s and 1s, one bit per item
    - 1 means "include this item in the knapsack"
    - 0 means "exclude this item"
    - We create 'size' such chromosomes, each randomly generated
    
    PARAMETERS:
        size      : number of chromosomes in the population (POPULATION_SIZE)
        num_items : length of each chromosome (number of items)
    
    RETURNS:
        A list of 'size' chromosomes (each a list of 0/1)
    
    EXAMPLE:
        initialize_population(3, 5) might return:
        [[1,0,1,0,1], [0,1,1,0,0], [1,1,0,0,1]]
    """
    population = []
    for _ in range(size):
        chromosome = [random.randint(0, 1) for _ in range(num_items)]
        population.append(chromosome)
    return population


# ============================================================
# 1.3 Fitness Function
# ============================================================
def fitness(chromosome, items, max_weight):
    """
    Evaluates how 'good' a chromosome (solution) is.
    
    HOW IT WORKS:
    - Sums the total weight of all selected items (where gene = 1)
    - Sums the total value of all selected items
    - If total weight exceeds max_weight → fitness = 0 (invalid solution)
    - Otherwise → fitness = total value (we want to maximize value)
    
    PARAMETERS:
        chromosome : list of 0/1 bits
        items      : list of (weight, value) tuples
        max_weight : knapsack capacity
    
    RETURNS:
        0 if the solution is infeasible (too heavy)
        total_value otherwise
    
    EXAMPLE:
        If chromosome = [1,0,1] and items = [(2,10),(5,20),(3,15)]
        Total weight = 2+3 = 5, Total value = 10+15 = 25
        If max_weight >= 5, returns 25; else returns 0
    """
    total_weight = 0
    total_value = 0
    for i, gene in enumerate(chromosome):
        if gene == 1:
            total_weight += items[i][0]
            total_value += items[i][1]
    if total_weight > max_weight:
        return 0
    return total_value


# ============================================================
# Weight Calculator (helper)
# ============================================================
def calculate_weight(chromosome, items):
    """
    Computes the total weight of items selected by a chromosome.
    
    HOW IT WORKS:
    - Iterates over each gene in the chromosome
    - If gene == 1, adds that item's weight to the total
    
    PARAMETERS:
        chromosome : list of 0/1 bits
        items      : list of (weight, value) tuples
    
    RETURNS:
        Integer total weight of selected items
    """
    return sum(items[i][0] for i, gene in enumerate(chromosome) if gene == 1)


# ============================================================
# 1.4a Roulette Wheel Selection
# ============================================================
def roulette_wheel_selection(population, items, max_weight):
    """
    Selects one parent using fitness-proportionate (roulette wheel) selection.
    
    HOW IT WORKS:
    - Calculates the fitness of every chromosome in the population
    - Computes total fitness across all chromosomes
    - If total fitness = 0 (all solutions infeasible), picks randomly
    - Otherwise, assigns each chromosome a "slice" of the wheel proportional
      to its fitness (better = bigger slice = higher chance of being picked)
    - Spins the wheel by picking a random number in [0, total_fitness]
    - Returns the chromosome whose cumulative fitness covers that number
    
    This mimics natural selection: fitter individuals are more likely to
    reproduce, but weaker ones still have a small chance.
    
    PARAMETERS:
        population : list of chromosomes
        items      : list of (weight, value) tuples
        max_weight : knapsack capacity
    
    RETURNS:
        One chromosome (list of 0/1) selected probabilistically
    """
    fitness_scores = [fitness(c, items, max_weight) for c in population]
    total_fitness = sum(fitness_scores)
    
    if total_fitness == 0:
        return random.choice(population)
    
    # Spin the roulette wheel
    pick = random.uniform(0, total_fitness)
    cumulative = 0
    for chromosome, score in zip(population, fitness_scores):
        cumulative += score
        if cumulative >= pick:
            return chromosome
    
    return population[-1]  # fallback


# ============================================================
# 1.4b Tournament Selection
# ============================================================
def tournament_selection(population, items, max_weight, k=3):
    """
    Selects one parent using tournament selection.
    
    HOW IT WORKS:
    - Randomly picks k chromosomes from the population (a "tournament")
    - Evaluates the fitness of each tournament participant
    - The one with the highest fitness wins the tournament and is returned
    
    Why tournament selection?
    - It's simpler and often faster than roulette wheel
    - It provides selection pressure without requiring fitness scaling
    - k controls the pressure: higher k → stronger pressure toward best solutions
    
    PARAMETERS:
        population : list of chromosomes
        items      : list of (weight, value) tuples
        max_weight : knapsack capacity
        k          : tournament size (default 3)
    
    RETURNS:
        The best chromosome among k randomly chosen ones
    """
    tournament = random.sample(population, k)
    best = max(tournament, key=lambda c: fitness(c, items, max_weight))
    return best


# ============================================================
# Selection Dispatcher
# ============================================================
def select_parent(population, items, max_weight, method):
    """
    Routes parent selection to the correct method based on user's choice.
    
    HOW IT WORKS:
    - If method == 'tournament', calls tournament_selection()
    - Otherwise, defaults to roulette_wheel_selection()
    
    PARAMETERS:
        population : list of chromosomes
        items      : list of (weight, value) tuples
        max_weight : knapsack capacity
        method     : string, 'roulette' or 'tournament'
    
    RETURNS:
        One selected parent chromosome
    """
    if method == "tournament":
        return tournament_selection(population, items, max_weight, k=TOURNAMENT_SIZE)
    else:
        return roulette_wheel_selection(population, items, max_weight)


# ============================================================
# 1.5 Crossover (Single-Point)
# ============================================================
def crossover(parent1, parent2):
    """
    Combines two parent chromosomes to create two offspring using single-point crossover.
    
    HOW IT WORKS:
    - Randomly selects one crossover point (index) along the chromosome length
    - Child 1 = left part of parent1 + right part of parent2
    - Child 2 = left part of parent2 + right part of parent1
    
    EXAMPLE (crossover point = 3):
        Parent1 = [1, 0, 1 | 0, 0, 1]
        Parent2 = [0, 1, 0 | 1, 1, 0]
        Child1  = [1, 0, 1 | 1, 1, 0]
        Child2  = [0, 1, 0 | 0, 0, 1]
    
    This mimics biological recombination, combining traits from both parents.
    
    PARAMETERS:
        parent1 : list of 0/1 (first parent chromosome)
        parent2 : list of 0/1 (second parent chromosome)
    
    RETURNS:
        Two child chromosomes (tuple of two lists)
    """
    point = random.randint(1, len(parent1) - 1)
    child1 = parent1[:point] + parent2[point:]
    child2 = parent2[:point] + parent1[point:]
    return child1, child2


# ============================================================
# 1.6 Mutation
# ============================================================
def mutate(chromosome, mutation_rate):
    """
    Randomly flips bits in a chromosome to introduce genetic diversity.
    
    HOW IT WORKS:
    - Iterates over every gene in the chromosome
    - For each gene, generates a random number between 0 and 1
    - If that random number < mutation_rate → flip the gene (0→1 or 1→0)
    - Otherwise → keep the gene unchanged
    
    WHY MUTATION MATTERS:
    - Without mutation, the algorithm might get stuck in local optima
    - Mutation introduces new traits that weren't in the original population
    - The rate (e.g., 0.05 = 5%) controls how often random flips occur
    - Too high → too random (like random search)
    - Too low → too slow to explore new solutions
    
    PARAMETERS:
        chromosome    : list of 0/1 bits
        mutation_rate : float between 0 and 1 (e.g., 0.05)
    
    RETURNS:
        Mutated chromosome (list of 0/1)
    """
    mutated = []
    for gene in chromosome:
        if random.random() < mutation_rate:
            mutated.append(1 - gene)   # flip: 0→1 or 1→0
        else:
            mutated.append(gene)
    return mutated


# ============================================================
# 1.7 Genetic Algorithm (Main Loop)
# ============================================================
def genetic_algorithm(items, max_weight, selection_method):
    """
    Runs the full Genetic Algorithm to solve the Knapsack Problem.
    
    HOW IT WORKS (Step by Step):
    
    STEP 1 - Initialize:
        Create a random population of chromosomes.
    
    STEP 2 - Evaluate:
        Find the best chromosome in the current population using fitness().
    
    STEP 3 - Evolve (repeat for GENERATIONS iterations):
        a) Select two parents using select_parent()
        b) Produce two children using crossover()
        c) Apply mutation to each child using mutate()
        d) Add children to the new population
        e) If the new generation's best > overall best, update best solution
    
    STEP 4 - Replace population:
        The new generation replaces the old one.
    
    STEP 5 - Return:
        After all generations, return the best chromosome found.
    
    This simulates Darwinian evolution: selection, reproduction, mutation —
    iteratively improving the population over generations.
    
    PARAMETERS:
        items            : list of (weight, value) tuples
        max_weight       : knapsack capacity
        selection_method : 'roulette' or 'tournament'
    
    RETURNS:
        best_chromosome : the best solution found (list of 0/1)
    """
    num_items = len(items)
    population = initialize_population(POPULATION_SIZE, num_items)
    
    # Track overall best solution
    best_chromosome = max(population, key=lambda c: fitness(c, items, max_weight))
    best_fitness = fitness(best_chromosome, items, max_weight)
    
    print(f"{'Gen':>5} | {'Best Fitness':>12} | {'Population Best':>15}")
    print("-" * 40)
    
    for generation in range(1, GENERATIONS + 1):
        new_population = []
        
        # Fill new population with offspring
        while len(new_population) < POPULATION_SIZE:
            parent1 = select_parent(population, items, max_weight, selection_method)
            parent2 = select_parent(population, items, max_weight, selection_method)
            
            child1, child2 = crossover(parent1, parent2)
            
            child1 = mutate(child1, MUTATION_RATE)
            child2 = mutate(child2, MUTATION_RATE)
            
            new_population.extend([child1, child2])
        
        # Trim to exact population size (crossover always produces pairs)
        population = new_population[:POPULATION_SIZE]
        
        # Find best in current generation
        gen_best = max(population, key=lambda c: fitness(c, items, max_weight))
        gen_best_fitness = fitness(gen_best, items, max_weight)
        
        # Update global best
        if gen_best_fitness > best_fitness:
            best_fitness = gen_best_fitness
            best_chromosome = gen_best[:]
        
        if generation % 10 == 0 or generation == 1:
            print(f"{generation:>5} | {best_fitness:>12} | {gen_best_fitness:>15}")
    
    print()
    return best_chromosome


# ============================================================
# 1.8 Display Solution
# ============================================================
def display_solution(solution, items):
    """
    Prints a human-readable summary of the final best solution.
    
    HOW IT WORKS:
    - Iterates over the chromosome and collects indices where gene == 1
    - Computes total weight and total value of selected items
    - Prints each selected item with its weight and value
    - Also displays the chromosome bit-string, fitness score,
      total weight, total value, and the selection method used
    
    PARAMETERS:
        solution : best chromosome (list of 0/1)
        items    : list of (weight, value) tuples
    
    PRINTS:
        A formatted summary of the knapsack solution
    """
    print("=" * 50)
    print("         BEST SOLUTION FOUND")
    print("=" * 50)
    
    selected_indices = [i for i, gene in enumerate(solution) if gene == 1]
    total_weight = sum(items[i][0] for i in selected_indices)
    total_value = sum(items[i][1] for i in selected_indices)
    
    print(f"\nChromosome : {solution}")
    print(f"\nSelected Items ({len(selected_indices)} items):")
    print(f"  {'Item #':>6}  {'Weight':>8}  {'Value':>8}")
    print(f"  {'-'*6}  {'-'*8}  {'-'*8}")
    for i in selected_indices:
        w, v = items[i]
        print(f"  {i+1:>6}  {w:>8}  {v:>8}")
    
    print(f"\n  Total Weight : {total_weight}")
    print(f"  Total Value  : {total_value}")
    print(f"  Fitness Score: {total_value}")
    print("=" * 50)


# ============================================================
# Main Entry Point
# ============================================================
def main():
    """
    Orchestrates the full program:
    1. Gets user input (dataset, capacity, selection method)
    2. Runs the genetic algorithm
    3. Displays the final best solution
    """
    # Step 1: Get user preferences
    chosen_items, max_w, sel_method = get_user_input()
    
    print(f"Running Genetic Algorithm...")
    print(f"  Items       : {len(chosen_items)}")
    print(f"  Max Weight  : {max_w}")
    print(f"  Population  : {POPULATION_SIZE}")
    print(f"  Generations : {GENERATIONS}")
    print(f"  Mutation    : {MUTATION_RATE}")
    print(f"  Selection   : {sel_method}\n")
    
    # Step 2: Run GA
    best = genetic_algorithm(chosen_items, max_w, sel_method)
    
    # Step 3: Display result
    display_solution(best, chosen_items)
    print(f"\n  Selection Method Used: {sel_method}")


if __name__ == "__main__":
    main()