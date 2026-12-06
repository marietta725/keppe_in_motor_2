Group report 

# Project title
we create a 200 x 200 grid containing a seed particle in the middle. we then create a mask of the grid in which each position adjacent to an occupied position is marked as "True". The walker is then initiated and runs until it reaches one of these positions adjacent to the existing cluster. at this point, the walk is stopped and both the cluster and the mask are updated.
-->Limitation: Due to the boundary conditions that were specified, the edges of the grid can be viewed as being adjacent to the opposing edge. this means that if a cluster grows to the edge of the grid, it can continue to grow on the other side of the grid. To avoid this, we make sure to always use a sufficient grid size where the cluster isn^t likely to reach the edge.

The main functions that dictate the random walk and the formation of the grid are located in the file dla_core.py. This file is referenced by the subsequent task-specific files.

Task 1.1: Most of the code used in task 1.1 is found in dla_core.py, as it is just a basic dla simulation. The function simulate_dla contains the start mode "random", where each walker is initiated on a random free site on the grid. When Task 1.1.py is run, the cpu time is measured while the simulate_dla function runs with the parameters that can be defined above. when the run is complete, a png file 

## Layout of the algorithm, functions to be created

Name the most important functions and mention their functionality, i.e., input and output.

      def myroutine(var1,var2):
          # does the following ...
          return ...

## How to run the code

Mention, how to run the code. Mention the parameters, in case your code has command line arguments. 

      python3 mycode.py
      python3 mycode,py arg1 arg2 

where arg1 and arg2 are ...

## Resulting files

Mention any resulting files and their format and meaning. 

## Successful tests

Summarize, which tests have been successfully passed to test your code. 

## Problems

Keep track of problems and yet unanswered questions so that all group members know where to focus next. 

## Results (speed tests etc.)

The beautiful part, where you report results, tables, files, or figures, after your code was able to run. 
