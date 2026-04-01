#NOTE: You will need to change various parts of this code. However, please keep
#the majority of the code intact (e.g., you may revise existing logic/functions and
#add new logic/functions, but don't completely rewrite the entire base code!)
#However, I would like all students to have the same problem instance, therefore
#please do not change anything relating to:
# random number generation
# number of items (should be 150)
# random problem instance
# weight limit of the knapsack
#------------------------------------------------------------------------------

#need some python libraries
import copy
import math
from random import Random

#to setup a random number generator, we will specify a "seed" value
seed = 5113
myPRNG = Random(seed)

#to setup a random number generator, we will specify a "seed" value
#need this for the random number generation -- do not change
seed = 51132023
myPRNG = Random(seed)

#to get a random number between 0 and 1, use this: myPRNG.random()
#to get a random number between lwrBnd and upprBnd, use this: myPRNG.uniform(lwrBnd,upprBnd)
#to get a random integer between lwrBnd and upprBnd, use this: myPRNG.randint(lwrBnd,upprBnd)

#number of elements in a solution
n = 150

#create an "instance" for the knapsack problem
value = []
for i in range(0,n):
    #value.append(round(myPRNG.expovariate(1/500)+1,1))
    value.append(round(myPRNG.triangular(150,2000,500),1))

weights = []
for i in range(0,n):
    weights.append(round(myPRNG.triangular(8,300,95),1))

#define max weight for the knapsack
maxWeight = 2500

#change anything you like below this line, but keep the gist of the program
#------------------------------------

#monitor the number of solutions evaluated
solutionsChecked = 0

#Simulated Annealing Parameters - these control the behavior of the algorithm
initialTemp = 1000  #starting temperature - high temperature allows for more exploration initially
alpha = 0.95        #cooling factor for exponential schedule - controls how quickly temperature drops
iterPerTemp = 10    #iterations at each temperature level - more iterations allow more exploration at each temperature

#function to evaluate a solution x
def evaluate(x):
    global solutionsChecked
    solutionsChecked += 1
    
    totalValue = 0
    totalWeight = 0
    
    #calculate the total value and weight of the solution
    for i in range(len(x)):
        totalValue += x[i]*value[i]
        totalWeight += x[i]*weights[i]
    
    # Apply stronger penalty for solutions that exceed the weight limit
    # This helps direct the search toward feasible solutions
    if totalWeight > maxWeight:
        penalty = 100 * (totalWeight - maxWeight)  # Penalty factor is large to discourage infeasible solutions
        return totalValue - penalty
    
    return totalValue

#function to compute the weight of solution x
def calcWeight(x):
    totalWeight = 0
    for i in range(len(x)):
        totalWeight += x[i]*weights[i]
    return totalWeight #returns total weight

#function to compute the value of a solution x
def calcValue(x):
    totalValue = 0
    for i in range(len(x)):
        totalValue += x[i]*value[i]
    return totalValue #returns total value

#function to count the number of items selected in solution x
def itemsSelected(x):
    count = 0
    for i in range(len(x)):
        if x[i] == 1:
            count += 1
    return count #returns the total number of items selected

#function to generate an initial solution based on value/weight ratio
def createInitialSolution():
    # Create a greedy initial solution based on value-to-weight ratio
    # This creates a higher quality starting point compared to a purely random solution
    x = [0] * n
    
    # Calculate value-to-weight ratios for all items
    ratios = []
    for i in range(n):
        ratios.append((i, value[i]/weights[i]))
    
    # Sort by ratio (descending) - higher ratios = more valuable items per unit weight
    ratios.sort(key=lambda x: x[1], reverse=True)
    
    currentWeight = 0
    
    # Add items in order of value-to-weight ratio until we approach the weight limit
    # Only fill to 90% of capacity to leave room for the algorithm to explore
    for idx, ratio in ratios:
        if currentWeight + weights[idx] <= maxWeight * 0.9:  # Stay at 90% of limit to allow exploration
            x[idx] = 1
            currentWeight += weights[idx]
    
    return x

#function to create a neighbor of solution x by flipping one bit
def neighborhood(x):
    # Create a copy of the solution to modify
    neighbor = copy.deepcopy(x)
    
    # Choose a random item to toggle (either add or remove from knapsack)
    bitToFlip = myPRNG.randint(0, n-1)
    
    # Flip the bit - if it was 1, make it 0 and vice versa
    if neighbor[bitToFlip] == 1:
        neighbor[bitToFlip] = 0
    else:
        neighbor[bitToFlip] = 1
    
    return neighbor

#cooling schedule 1: exponential cooling - multiplies current temperature by a factor
def exponentialCooling(t0, k, alpha=0.95):
    # Temperature decreases by a constant factor each time
    # This creates a rapid initial decrease that slows over time
    return t0 * (alpha ** k)

#cooling schedule 2: linear fraction cooling - decreases temperature by a fraction over time
def linearFractionCooling(t0, k):
    # Temperature decreases more linearly
    # Allows for more exploration early in the search process
    return t0 / (1 + 0.9*k)

#post-process to ensure solution feasibility - removes items if weight is exceeded
def makeFeaisble(solution):
    # If solution is already feasible, return it
    if calcWeight(solution) <= maxWeight:
        return solution
    
    # Create a copy of the solution to modify
    feasibleSol = copy.deepcopy(solution)
    currentWeight = calcWeight(feasibleSol)
    
    # Calculate value-to-weight ratios for selected items
    selectedItems = []
    for i in range(n):
        if feasibleSol[i] == 1:
            selectedItems.append((i, value[i]/weights[i]))
    
    # Sort by value-to-weight ratio (ascending to remove worst items first)
    # This removes the least valuable items per unit weight first
    selectedItems.sort(key=lambda x: x[1])
    
    # Remove items until weight is under the limit
    for idx, ratio in selectedItems:
        if currentWeight <= maxWeight:
            break
        
        feasibleSol[idx] = 0
        currentWeight -= weights[idx]
    
    return feasibleSol

#simulated annealing algorithm
def simulatedAnnealing(t0, coolingSchedule, Mk, maxIterations=10000):
    # Reset solutions checked counter
    global solutionsChecked
    solutionsChecked = 0
    
    # Create and evaluate initial solution
    current = createInitialSolution()
    currentEval = evaluate(current)
    
    # Track best solution found
    best = copy.deepcopy(current)
    bestEval = currentEval
    
    # Initialize temperature and counters
    temp = t0
    iteration = 0
    tempIterations = 0  # temperature level counter
    tempCount = 1  # number of temperature changes
    
    # Main Simulated Annealing loop - continues until max iterations or minimum temperature reached
    while iteration < maxIterations:
        # Perform Mk iterations at this temperature level
        for m in range(Mk):
            if iteration >= maxIterations:
                break
                
            # Create neighbor solution by flipping one bit (add or remove one item)
            neighbor = neighborhood(current)
            neighborEval = evaluate(neighbor)
            
            # Calculate change in objective value
            delta = neighborEval - currentEval
            
            # Determine whether to accept neighbor
            if delta > 0:  # Better solution - always accept
                current = copy.deepcopy(neighbor)
                currentEval = neighborEval
                
                # Update best solution if needed
                if currentEval > bestEval:
                    best = copy.deepcopy(current)
                    bestEval = currentEval
            else:  # Worse solution - accept with probability based on temperature
                # Calculate acceptance probability 
                # At high temps, most worse solutions are accepted
                # At low temps, very few worse solutions are accepted
                p = math.exp(delta / temp)
                
                # Accept with probability p
                if myPRNG.random() < p:
                    current = copy.deepcopy(neighbor)
                    currentEval = neighborEval
            
            iteration += 1
        
        # Update temperature according to cooling schedule
        tempIterations += 1
        temp = coolingSchedule(t0, tempIterations)
        tempCount += 1
        
        # Stopping criterion - minimum temperature
        # When temp is very low, SA behaves like hill climbing
        if temp < 0.1:
            break
    
    # Post-process to ensure solution is feasible by removing items if needed
    best_feasible = makeFeaisble(best)
    
    # Recalculate value after potential modification
    best_value = calcValue(best_feasible)
    best_weight = calcWeight(best_feasible)
    
    # Return results
    return {
        "solution": best_feasible,
        "value": best_value,
        "weight": best_weight,
        "items_selected": itemsSelected(best_feasible),
        "iterations": iteration,
        "temperatures": tempCount,
        "feasible": True  # Should be feasible after post-processing
    }

#function to print a solution
def printSolution(result):
    print("Solution Summary: ")
    print("Value:", result["value"])
    print("Weight:", result["weight"], "/", maxWeight)
    print("Items Selected:", result["items_selected"])
    print("Feasible:", result["feasible"])
    print("Iterations:", result["iterations"])
    print("Temperature Levels:", result["temperatures"])

def main():
    print("Knapsack Problem - Simulated Annealing")
    
    # Test different configurations of SA parameters
    # Different combinations of:
    # - Initial temperature (t0)
    # - Cooling schedules
    # - Iterations per temperature (Mk)
    configs = [
        # Config 1: High initial temp, linear fraction cooling, few iterations per temp
        {
            "name": "SA-1",
            "t0": 1000,
            "cooling": "t0/(1+0.9k)",
            "coolingFunc": linearFractionCooling,
            "Mk": 10
        },
        # Config 2: Medium temp, exponential cooling, more iterations per temp
        {
            "name": "SA-2",
            "t0": 800,
            "cooling": "0.99t[k-1]",
            "coolingFunc": lambda t0, k: exponentialCooling(t0, k, alpha=0.99),
            "Mk": 50
        },
        # Config 3: Higher temp, slow exponential cooling, more iterations per temp
        {
            "name": "SA-3",
            "t0": 1200,
            "cooling": "0.99t[k-1]",
            "coolingFunc": lambda t0, k: exponentialCooling(t0, k, alpha=0.99),
            "Mk": 50
        }
    ]
    
    # Run the configurations and store results
    results = []
    
    for config in configs:
        print(f"\nRunning {config['name']} with t0={config['t0']}, cooling={config['cooling']}, Mk={config['Mk']}...")
        
        # Run with the current configuration
        result = simulatedAnnealing(
            t0=config['t0'],
            coolingSchedule=config['coolingFunc'],
            Mk=config['Mk']
        )
        
        # Add config details to result
        result["config"] = config
        results.append(result)
        
        # Display this result
        printSolution(result)
    
    # Print summary table
    print("\nResults Summary Table:")
    print("Method\tt0\tCooling\tMk\t# of temps\tIterations\tItems\tWeight\tValue")
    
    for result in results:
        config = result["config"]
        print(f"{config['name']}\t{config['t0']}\t{config['cooling']}\t{config['Mk']}\t{result['temperatures']}\t{result['iterations']}\t{result['items_selected']}\t{result['weight']:.1f}\t{result['value']:.1f}")
    
    # Print best overall solution
    bestResult = max(results, key=lambda x: x["value"])
    print("\nBest Overall Solution:")
    print(f"Configuration: {bestResult['config']['name']}")
    printSolution(bestResult)

if __name__ == "__main__":
    main()