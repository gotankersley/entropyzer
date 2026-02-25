from itertools import groupby
import sys

# --- Shared Logic for New RLE Variant ---

def get_new_rle_cost_delta(current_run, extending, A):
	"""
	Calculates cost delta for the 'Duplicated Header' RLE variant.
	Scheme: AA.. -> [A, A, Count]
	Max Count = A - 1
	Max Run in Block = 2 + (A - 1) = A + 1
	"""
	max_run_in_block = A + 1
	
	if not extending:
		# Different symbol -> New literal (Cost 1)
		return 1, 1
	else:
		# Extending the run
		if current_run == max_run_in_block:
			# Block is full (e.g., AA2). Next char 'A' starts new run.
			return 1, 1
		
		new_run = current_run + 1
		
		if new_run == 2:
			# Transition 1 -> 2
			# Literal 'A' (Len 1) becomes 'AA0' (Len 3)
			# Cost increase: 3 - 1 = +2
			return 2, new_run
		
		else:
			# Transition 2 -> 3 -> ... -> Max
			# 'AA0' (Len 3) -> 'AA1' (Len 3)
			# Cost increase: 0
			return 0, new_run

def count_completions_new(length_to_go, current_run_len, A, memo):
	"""
	DP Function to count valid completions with specific costs.
	"""
	state = (length_to_go, current_run_len)
	if state in memo: return memo[state]
	
	if length_to_go == 0:
		return {0: 1}
	
	results = {}
	
	# Branch 1: Same Symbol
	delta_same, next_run_same = get_new_rle_cost_delta(current_run_len, True, A)
	res_same = count_completions_new(length_to_go - 1, next_run_same, A, memo)
	for cost, count in res_same.items():
		tot = cost + delta_same
		results[tot] = results.get(tot, 0) + count
		
	# Branch 2: Different Symbol
	if A > 1:
		delta_diff, next_run_diff = get_new_rle_cost_delta(current_run_len, False, A)
		res_diff = count_completions_new(length_to_go - 1, next_run_diff, A, memo)
		for cost, count in res_diff.items():
			tot = cost + delta_diff
			results[tot] = results.get(tot, 0) + count * (A - 1)
			
	memo[state] = results
	return results

# --- Ranking Function ---

def rank_rle_rep(input_sequence, A, N):
	memo = {}
	
	# 1. Calculate Target Cost
	target_cost = 0
	sim_run = 0
	for i, x in enumerate(input_sequence):
		if i == 0:
			delta, sim_run = 1, 1
		else:
			extending = (x == input_sequence[i-1])
			delta, sim_run = get_new_rle_cost_delta(sim_run, extending, A)
		target_cost += delta
		
	rank = 0
	
	# 2. Count Strictly Smaller RLE Lengths
	# Initial state: We need to place N items. 
	# First item always costs 1 and starts run 1.
	# So we look at completions for N-1 items starting with run 1.
	initial_counts = count_completions_new(N - 1, 1, A, memo)
	
	for cost, count in initial_counts.items():
		total_cost = cost + 1 # +1 for the first char
		if total_cost < target_cost:
			rank += count * A

	# 3. Lexicographical Check (Same RLE Length)
	prefix_cost = 0
	prefix_run = 0
	
	for i in range(N):
		actual_char = input_sequence[i]
		
		# Try smaller symbols
		for v in range(actual_char):
			if i == 0:
				delta, nxt_run = 1, 1
			else:
				extending = (v == input_sequence[i-1])
				delta, nxt_run = get_new_rle_cost_delta(prefix_run, extending, A)
			
			branch_cost = prefix_cost + delta
			remaining = N - 1 - i
			
			if remaining == 0:
				if branch_cost == target_cost:
					rank += 1
			else:
				ways = count_completions_new(remaining, nxt_run, A, memo)
				needed = target_cost - branch_cost
				if needed in ways:
					rank += ways[needed]
		
		# Advance state
		if i == 0:
			prefix_cost, prefix_run = 1, 1
		else:
			extending = (actual_char == input_sequence[i-1])
			delta, prefix_run = get_new_rle_cost_delta(prefix_run, extending, A)
			prefix_cost += delta
			
	return rank

# --- Unranking Function ---

def unrank_rle_rep(rank, A, N):
	memo = {}
	
	# 1. Determine Target Length
	suffix_counts = count_completions_new(N - 1, 1, A, memo)
	possible_lengths = sorted([c + 1 for c in suffix_counts.keys()])
	
	target_len = -1
	for L in possible_lengths:
		count = suffix_counts.get(L - 1, 0) * A
		if rank < count:
			target_len = L
			break
		else:
			rank -= count
			
	if target_len == -1: return None
	
	# 2. Reconstruct Sequence
	result = []
	curr_cost = 0
	curr_run = 0
	
	for i in range(N):
		found = False
		for val in range(A):
			if i == 0:
				delta, nxt_run = 1, 1
			else:
				extending = (val == result[-1])
				delta, nxt_run = get_new_rle_cost_delta(curr_run, extending, A)
			
			if curr_cost + delta > target_len: continue
			
			remaining = N - 1 - i
			if remaining == 0:
				ways = 1 if (curr_cost + delta == target_len) else 0
			else:
				ways_map = count_completions_new(remaining, nxt_run, A, memo)
				needed = target_len - (curr_cost + delta)
				ways = ways_map.get(needed, 0)
			
			if rank < ways:
				result.append(val)
				curr_cost += delta
				curr_run = nxt_run
				found = True
				break
			else:
				rank -= ways
		
		if not found: return None
		
	return result

#TODO - max cap repeats
def rle_rep_encode(data, maxSym):	
	encoded_list = []
	for key, group in groupby(data):
		count = sum(1 for _ in group) # Count items in the group
		if count >= 3: encoded_list += [key, key, count-3] # Append count and character		
		else: encoded_list.append(key)	
	return encoded_list