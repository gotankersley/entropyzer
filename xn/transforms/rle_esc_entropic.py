from itertools import groupby

	
def rank_rle_esc(input_sequence, A, N):
	"""
	Calculates the rank of a sequence based on RLE length (primary) 
	and Lexicographical order (secondary).
	
	N: Length of the sequence
	A: Alphabet size (Symbols 0 to A-1)
	input_sequence: List of integers
	"""
		
	# The count in the RLE block is 0-indexed (0..A-1).
	# It represents run lengths of 4..(4 + A - 1).
	MAX_RUN_IN_BLOCK = 4 + (A - 1)
	# Memoization for the DP function
	memo = {}

	def get_cost_delta_and_next_run(current_run, extending):
		"""
		Calculates the change in cost and the next run length state.
		current_run: Length of the active run of identical symbols.
		extending: True if the next symbol is the SAME as the current run.
		"""
		if not extending:
			# Different symbol: The current run ends. 
			# The new symbol is a literal, starting a new run of 1.
			# Cost increases by 1.
			return 1, 1
		else:
			# Same symbol: Extending the current run.
			
			# Case 1: The current block is already full.
			# The previous block is effectively closed (cost 3).
			# This new symbol must start a NEW run of 1 (as a literal).
			if current_run == MAX_RUN_IN_BLOCK:
				return 1, 1
			
			new_run = current_run + 1
			
			# Case 2: Run length 1->2 or 2->3.
			# Cost increases by 1 (Literal -> 2 Literals -> 3 Literals)
			if new_run <= 3:
				return 1, new_run
			
			# Case 3: Run length 3->4.
			# 3 Literals (Cost 3) become [Esc, 0, Sym] (Cost 3).
			# No change in total cost.
			elif new_run == 4:
				return 0, new_run
				
			# Case 4: Run length 4->5, 5->6, etc.
			# [Esc, 0, Sym] -> [Esc, 1, Sym].
			# Cost stays constant at 3.
			else:
				return 0, new_run

	def count_completions(length_to_go, current_run_len):
		"""
		DP Function: Returns a frequency map { accumulated_cost: count_of_sequences }
		for generating the remaining 'length_to_go' symbols, given that
		we are currently ending in a run of 'current_run_len'.
		"""
		state = (length_to_go, current_run_len)
		if state in memo:
			return memo[state]
		
		# Base Case: No more symbols to place, 0 added cost, 1 way.
		if length_to_go == 0:
			return {0: 1}
		
		results = {}
		
		# Option A: Add the SAME symbol (1 choice)
		delta_same, next_run_same = get_cost_delta_and_next_run(current_run_len, extending=True)
		res_same = count_completions(length_to_go - 1, next_run_same)
		
		for cost, count in res_same.items():
			tot = cost + delta_same
			results[tot] = results.get(tot, 0) + count
			
		# Option B: Add a DIFFERENT symbol (A-1 choices)
		if A > 1:
			delta_diff, next_run_diff = get_cost_delta_and_next_run(current_run_len, extending=False)
			res_diff = count_completions(length_to_go - 1, next_run_diff)
			
			for cost, count in res_diff.items():
				tot = cost + delta_diff
				# Multiply by (A-1) because any of the other symbols work identically
				results[tot] = results.get(tot, 0) + count * (A - 1)
				
		memo[state] = results
		return results

	# --- Step 1: Calculate Target RLE Length ---
	# We define the "state" before the first symbol as having run=0.
	# The first symbol effectively acts as a "Different" symbol (breaking the void),
	# starting a run of 1 and adding cost 1.
	target_rle_len = 0
	sim_run = 0
	
	for i, x in enumerate(input_sequence):
		# Determine if we are extending the previous run
		is_extension = False
		if i > 0 and x == input_sequence[i-1]:
			is_extension = True
			
		# For the very first element, we simulate 'breaking' from nothing to start run 1
		if i == 0:
			delta = 1
			sim_run = 1
		else:
			delta, sim_run = get_cost_delta_and_next_run(sim_run, is_extension)
			
		target_rle_len += delta
	
	rank = 0
	
	# --- Step 2: Add sequences with STRICTLY SMALLER RLE Length ---
	# We calculate counts for a sequence of length N starting from scratch.
	# Conceptually, this is N-1 steps starting from a run of 1 (the first char).
	# We multiply by A because the first char can be any of the A symbols.
	
	full_seq_counts = count_completions(N - 1, 1)
	
	for cost, count in full_seq_counts.items():
		total_cost = cost + 1 # +1 for the cost of the first character
		if total_cost < target_rle_len:
			rank += count * A

	# --- Step 3: Add sequences with EQUAL RLE Length but LEXICOGRAPHICALLY SMALLER ---
	# We iterate through the input sequence, trying to place a smaller digit `v`
	# at current position `i`, and then counting valid completions.
	
	prefix_cost = 0
	prefix_run = 0
	
	for i in range(N):
		actual_char = input_sequence[i]
		
		# Try all symbols strictly smaller than the actual one at this position
		for v in range(actual_char):
			# Calculate the state transition if we were to pick 'v'
			if i == 0:
				delta = 1
				nxt_run = 1
			else:
				prev_char = input_sequence[i-1]
				extending = (v == prev_char)
				delta, nxt_run = get_cost_delta_and_next_run(prefix_run, extending)
			
			current_branch_cost = prefix_cost + delta
			
			# Check how many ways we can finish the sequence to match target_rle_len
			remaining_len = N - 1 - i
			
			if remaining_len == 0:
				if current_branch_cost == target_rle_len:
					rank += 1
			else:
				ways = count_completions(remaining_len, nxt_run)
				needed = target_rle_len - current_branch_cost
				if needed in ways:
					rank += ways[needed]
					
		# Update the prefix state to match the ACTUAL character for the next iteration
		if i == 0:
			prefix_cost += 1
			prefix_run = 1
		else:
			extending = (actual_char == input_sequence[i-1])
			delta, prefix_run = get_cost_delta_and_next_run(prefix_run, extending)
			prefix_cost += delta
			
	return rank

def unrank_rle_esc(rank, A, N):
	"""
	Reconstructs the original sequence of length N with alphabet size A 
	given its integer rank.
	"""
	
	# Constants matching the RLE scheme
	MAX_RUN_IN_BLOCK = 4 + (A - 1)
	
	# Memoization for the DP function
	memo = {}

	# --- Helper: State Transition Logic ---
	def get_cost_delta_and_next_run(current_run, extending):
		"""
		Returns (added_cost, next_run_length)
		"""
		if not extending:
			# Different symbol -> Break run, new literal (cost 1)
			return 1, 1
		else:
			# Same symbol -> Extend run
			if current_run == MAX_RUN_IN_BLOCK:
				# Block full -> Flush (cost fixed), start new literal (cost 1)
				return 1, 1
			
			new_run = current_run + 1
			if new_run <= 3:
				return 1, new_run # 1->2, 2->3 (Cost increases)
			elif new_run == 4:
				return 0, new_run # 3->4 (Compression absorbs cost)
			else:
				return 0, new_run # 4->5... (Cost constant)

	# --- Helper: Counting DP ---
	def count_completions(length_to_go, current_run_len):
		"""
		Returns { accumulated_cost: number_of_sequences }
		for the remaining sequence suffix.
		"""
		state = (length_to_go, current_run_len)
		if state in memo: return memo[state]
		
		if length_to_go == 0:
			return {0: 1}
		
		results = {}
		
		# Branch 1: Add SAME symbol
		delta_same, next_run_same = get_cost_delta_and_next_run(current_run_len, extending=True)
		res_same = count_completions(length_to_go - 1, next_run_same)
		for cost, count in res_same.items():
			tot = cost + delta_same
			results[tot] = results.get(tot, 0) + count
			
		# Branch 2: Add DIFFERENT symbol
		if A > 1:
			delta_diff, next_run_diff = get_cost_delta_and_next_run(current_run_len, extending=False)
			res_diff = count_completions(length_to_go - 1, next_run_diff)
			for cost, count in res_diff.items():
				tot = cost + delta_diff
				# Multiply by (A-1) for the other available symbols
				results[tot] = results.get(tot, 0) + count * (A - 1)
				
		memo[state] = results
		return results

	# --- Step 1: Identify Target RLE Length ---
	# We first determine the RLE length of the sequence associated with 'rank'.
	# We do this by summing total sequences for each length 
	# and subtracting from 'rank' until we find the correct bucket.
	
	# Get costs for the suffix (N-1 items). 
	# Total Cost = Suffix Cost + 1 (for the first item).
	suffix_counts = count_completions(N - 1, 1)
	
	# Sort possible total lengths to process from shortest to longest
	possible_total_lengths = sorted([c + 1 for c in suffix_counts.keys()])
	
	target_rle_len = -1
	
	for L in possible_total_lengths:
		# The number of sequences with Total Length L is:
		# (Ways to complete suffix with cost L-1) * (A possible starting symbols)
		count_for_L = suffix_counts.get(L - 1, 0) * A
		
		if rank < count_for_L:
			target_rle_len = L
			break
		else:
			rank -= count_for_L
			
	if target_rle_len == -1:
		raise ValueError("Rank is out of bounds for the given N and A")

	# --- Step 2: Reconstruct the Sequence Lexicographically ---
	result_seq = []
	current_cost = 0
	current_run = 0 
	
	for i in range(N):
		# Find the correct symbol for position 'i'
		found_symbol = False
		
		for val in range(A):
			# 1. Determine the state transition if we pick 'val'
			if i == 0:
				cost_inc = 1
				next_run = 1
			else:
				prev_val = result_seq[-1]
				extending = (val == prev_val)
				cost_inc, next_run = get_cost_delta_and_next_run(current_run, extending)
			
			# 2. Check if this path is valid (won't exceed target length)
			if current_cost + cost_inc > target_rle_len:
				continue 
			
			# 3. Count how many valid sequences start with this prefix
			remaining = N - 1 - i
			
			if remaining == 0:
				# If valid and matches exact cost, there is 1 path
				num_ways = 1 if (current_cost + cost_inc == target_rle_len) else 0
			else:
				ways_map = count_completions(remaining, next_run)
				needed = target_rle_len - (current_cost + cost_inc)
				num_ways = ways_map.get(needed, 0)
			
			# 4. Decide: Does the target rank lie within this branch?
			if rank < num_ways:
				# Yes: Pick this symbol and move to the next position
				result_seq.append(val)
				current_cost += cost_inc
				current_run = next_run
				found_symbol = True
				break
			else:
				# No: Skip this branch and subtract its count from rank
				rank -= num_ways
		
		if not found_symbol:
			raise ValueError("Could not reconstruct sequence (logic error)")

	return result_seq

def rle_esc_encode(data, maxSym):
	escapeCode = maxSym
	encoded_list = []
	for key, group in groupby(data):
		count = sum(1 for _ in group) # Count items in the group
		if count > 3: encoded_list += [escapeCode, count-(4), key] # Append count and character		
		else:
			for k in range(count):
				encoded_list.append(key)	
	return encoded_list
	
