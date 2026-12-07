Group report 

# DLA
we create a 201 x 201 grid containing a seed particle in the middle. we then create a mask of the grid in which each position adjacent to an occupied position is marked as "True". The walker is then initiated and runs until it reaches one of these positions adjacent to the existing cluster. at this point, the walk is stopped and both the cluster and the mask are updated.
-->Limitation: Due to the boundary conditions that were specified, the edges of the grid can be viewed as being adjacent to the opposing edge. this means that if a cluster grows to the edge of the grid, it can continue to grow on the other side of the grid. To avoid this, we make sure to always use a sufficient grid size where the cluster isn^t likely to reach the edge.

The main functions that dictate the random walk and the formation of the grid are located in the file dla_core.py. This file is referenced by the subsequent task-specific files.

## Task 1.1: 
Most of the code used in task 1.1 is found in dla_core.py, as it is just a basic dla simulation. The function simulate_dla contains the start mode "random", where each walker is initiated on a random free site on the grid. When Task 1.1.py is run, the cpu time is measured while the simulate_dla function runs with the parameters that can be defined above. when the run is complete, a png file showing the plotted cluster is created. There were no big difficulties here apart from having to restructure the files later on.

<img src="task_1.1_cluster.png" width="50%">

the result of a run with 1000 walkers, cpu time: 38.575 s 
## Task 1.2: 
Does almost exactly what 1.1 does but instead uses the start mode "circle" which places each new walker on a circle with r = d+1 (d being the largest distance from the center to an edge of the cluster). To do this, we use the following code:
radius = max_radius + 1.0
            while True:
                angle = rng.uniform(0.0, 2.0 * np.pi)
                x = int(round(center + radius * np.cos(angle))) % size
                y = int(round(center + radius * np.sin(angle))) % size
                if not cluster[x, y]:
                    break
this gives us a random angle for which we then compute the corresponding x and y value for the given d, giving us a random point on the circle. Since we need a discrete grid position, we round the x and y coordinates to the nearest point.
there were no big difficulties here. It should be noted that the cpu time for task 1.2 is drastically lower than that for task 1.1 because each walker is initiated closer to the cluster, reducing the average number of steps it has to take to reach the cluster.

<img src="task_1.2_cluster.png" width="50%">

the cluster obtained from a run with 1000 walkers, cpu time: 8.218 s

## Testing for 1.1 and 1.2
Most of the code was written using Codex and ChatGPT 6 Luna. To test the code, each file was run under various parameters L and N, to observe and compare the results and cpu times. Ultimately, the code was handed over to claude code running Sonnett 5.5 for a second examination.

## Task 1.3: 
Task 1.3 runs the codes for Task 1.1 and 1.2 M times and plots the superposition of the 50 clusters for each of the two start modes. The result is a plot of the two heatmaps, one for each start mode, alongside the plots for the radial mass, each of which recieves a linear fit. main() also calculates D_f and prints it along with the cpu time.
 The primary difficulty here was the fact that each simulation for tasks 1.1 and 1.2 have a cpu time of around 40 seconds and 8 seconds respectively, which means that 1.3 takes extremely long to compute. This made testing quite difficult because each simulation had to be run with very low parameters for L, N and M, which in turn resulted in a higher error for D_f. once again, the code was tested primarily by comparing the outputs for different parameters. The plot for m(r) was deemed adequate when it returned a near-linear segment in the middle before reaching a plateau at m_final. Once again, Claude Sonnett 5.5 was used for a final inspection of the code.
Results: This data was obtained by running Task 1.3 with the following parameters: L = 200, N = 1000, M = 50, BOOTSTRAP_SAMPLES = 500
<img src="task_1.3_heatmaps.png" width="100%">
heatmap showing the superimposed clusters for each initiation method.

<img src="task_1.3_radial_mass_fit.png" width="50%">
plot of the change in mass as a function of the cluster radius complete with linear fits. 

Finally, D_f and its respective error bars along with computing times for each start mode:
random starts: Df = 1.595 ± 0.006 (bootstrap SD), CPU time = 1814.09 s
circle starts: Df = 1.587 ± 0.007 (bootstrap SD), CPU time = 579.56 s

## Task 1.4:
This runs the simulations from task 1.1 and 1.2 and crates a gif for each start mode. The gif shows the moves of the first few walkers (number of these walkers can be dictated via ANIMATED_WALKERS), whith FRAME_STRIDE dictating the number of steps between each frame. Beyond ANIMATED_WALKERS runs, the gif only shows the frame where each walker is deposited on the cluster. this is done to make the gif shorter and more visually appealing. MAX_FRAMES_PER_WALKER serves as a hard stop for when a particle takes extremely long to reach the cluster. If the walk takes long enough for this number of frames to be added, the animation skips to the point where it has reached the cluster.
<img src="task_1.4_random_start.gif" width="45%">
<img src="task_1.4_circle_start.gif" width="45%">

the two resulting gifs after running the simulation with L = 100, N_WALKERS = 1000, ANIMATED_WALKERS = 20, RANDOM_SEED = 42, FRAME_STRIDE = 10, MAX_FRAMES_PER_WALKER = 50

How to run:
The code for each task can be run via the terminal by typing python "task_1.X.py" (with X being the desired subtask). please note that, at the moment, the filename for task 1.1 features a whitespace instead of an underscore. 

## Task 2.3
The underlying principles remain the same as in Task 1. We create a new file dla_core_3d.py which serves as the fundamental mechanism of the walker in 3d. We create a 41 x 41 x 41 grid containing a seed particle in the center. we then initiate our walker from a random position on the grid (if StartMode3D == "random"), or on a sphere with radius R+1 (if StartMode3D == "sphere"). Just like in Task 1, we create a mask containing all viable attachment sites, which stop the walker if reached. Just like in the dla_core.py file in 2d, dla_core_3d.py treats the edges of the box as being connected to the opposing side of the box. This means that for sufficiently large N, the cluster may grow beyond the boundary of the grid and continue to grow into the box from the opposing face. 

Running task_2.3.py runs the simulation with both start modes. The following two images were obtained by running task_2.3.py with L = 100 and N = 1000. cpu time was 70.704 s and 38.985 s respectively for random starts and sphere starts. For the sake of reducing cpu time and improving the legibility of the plots, the 3d simulations were tested on significantly smaller grids. 

<img src="task_2.3_random_start.png" width="45%">
<img src="task_2.3_sphere_start.png" width="45%">
task_2.3_ensemble.py creates the heatmaps for our superimposed clusters. They are presented as gifs which sequentially show the heatmaps for each z-level, moving from the bottom of the 3D grid to the top. The primary difficulty here lie in finding a way to make the superimposed clusters visible and easily legible. for the sake of simplicity and ease of comparison, the gif format described above was selected.

<img src="task_2.3_random_heatmap_z_slices.gif" width = "45%">
<img src="task_2.3_sphere_heatmap_z_slices.gif" width = "45%">
the respective heatmaps for start mode "random" and "sphere" respectively, plotted from the parameters L = 100, N = 2000, M = 30, BOOTSTRAP_SAMPLES = 300, with cpu time 3086.59 s and 1705.63 s for random starts and sphere starts respectively.

Additionally, the radial masses were plotted and D_f was computed (random starts: Df = 2.179 ± 0.010 (bootstrap SD), CPU time = 3086.59 s, sphere starts: Df = 2.171 ± 0.010 (bootstrap SD), CPU time = 1705.63 s). The obtained values for Df were significantly lower than the expected literary value of roughly 2.5, which is most likely due to the fairly low parameters for N and M. To gain full confiedence regarding the correctness of our code, simulations with larger parameters would have to be run, which would in turn lead to extremely high cpu times.

<img src="task_2.3_radial_mass_fit.png" width="50%">

Finally, Task 2.3_animation.py creates gifs analogous to task_1.4.py but in 3d.

<img src="task_2.3_random_start.gif" width="45%">
<img src="task_2.3_sphere_start.gif" width="45%">

The code for task 2.3 was tested similarly to that for task 1, with visual inspections of different simulation products being the primary method of investigation. It can therefore not be guaranteed that the code holds up under extreme or unusual variables, though some error messages have been embedded in the code. Ultimately, the Code was once again handed over to Claude Sonnett 5.5 for a final inspection.
