from functools import lru_cache
from math import ceil, log2, comb
from ..lib.baselib import I
from ..seq import CHAR_CODES, CHAR_INDEXES


@lru_cache(maxsize=10000)
def count_with_sum_math(length, target_sum, alphabet_size):
	"""Calculates exact number of sequences for a specific sum."""
	if target_sum < 0 or target_sum > length * (alphabet_size - 1):
		return 0
	if length == 0:
		return 1 if target_sum == 0 else 0
		
	count = 0
	max_k = min(length, target_sum // alphabet_size)
	for k in range(max_k + 1):
		sign = 1 if k % 2 == 0 else -1
		comb1 = comb(length, k)
		comb2 = comb(target_sum - k * alphabet_size + length - 1, length - 1)
		count += sign * comb1 * comb2
	return count

def cumulative_count_math(length, max_sum, alphabet_size):
	"""
	Directly calculates the total number of sequences with sum <= max_sum.
	This skips the need to loop and sum up individual counts.
	"""
	if max_sum < 0:
		return 0
	if max_sum >= length * (alphabet_size - 1):
		return alphabet_size ** length	# All possible sequences
		
	count = 0
	max_k = min(length, max_sum // alphabet_size)
	for k in range(max_k + 1):
		sign = 1 if k % 2 == 0 else -1
		comb1 = comb(length, k)
		# Note the slight mathematical shift here compared to exact count
		comb2 = comb(max_sum - k * alphabet_size + length, length) 
		count += sign * comb1 * comb2
	return count

def unrank_combinatorial_sequence(rank, N, maxSym):#alphabet_str="ABC"):
	"""
	Highly optimized unranking function suitable for very large sequences.
	"""
	A = maxSym #len(alphabet_str)
	
	# --- Step 1: Binary search to find the target_sum ---
	# The lowest possible sum is 0, highest is N * (A - 1)
	low = 0
	high = N * (A - 1)
	target_sum = 0
	
	while low <= high:
		mid = (low + high) // 2
		# How many sequences have a sum <= mid?
		if cumulative_count_math(N, mid, A) > rank:
			target_sum = mid
			high = mid - 1
		else:
			low = mid + 1
			
	# Remove the sequences strictly smaller than our target_sum bucket
	if target_sum > 0:
		rank -= cumulative_count_math(N, target_sum - 1, A)
		
	# --- Step 2: Determine the characters one by one ---
	sequence = []
	current_remaining_sum = target_sum
	
	for i in range(N):
		remaining_len = N - 1 - i
		
		# Try characters from 'A' upwards
		for val in range(A):
			needed_sum_for_rest = current_remaining_sum - val
			
			# Fast check if it's mathematically impossible
			if needed_sum_for_rest < 0 or needed_sum_for_rest > remaining_len * (A - 1):
				ways = 0
			else:
				ways = count_with_sum_math(remaining_len, needed_sum_for_rest, A)
			
			if rank < ways:
				#sequence.append(alphabet_str[val])
				sequence.append(val)
				current_remaining_sum -= val
				break
			else:
				rank -= ways
				
	#return "".join(sequence)
	return sequence

	
def get_combinatorial_rank(sequence, maxSym):
	"""
	Calculates the rank of a combinatorial sequence.
	Rule: Ordered by Sum of Indices (Primary) -> Lexicographical (Secondary).
	"""
	n = len(sequence)
	a = maxSym#len(alphabet_str)
	#char_to_val = {c: i for i, c in enumerate(alphabet_str)}
	
	# Calculate target sum of the input sequence
	seq_values = sequence#[char_to_val[c] for c in sequence]
	total_sum = sum(seq_values)
	
	rank = 0
	
	# 1. Add count of all sequences with a strictly smaller Sum
	for s in range(total_sum):
		rank += count_with_sum_math(n, s, a)
		
	# 2. Add count of sequences with the SAME Sum but lexicographically smaller
	current_prefix_sum = 0
	for i in range(n):
		current_val = seq_values[i]
		
		# Check characters smaller than the current one at this position
		for v in range(current_val):
			remaining_sum = total_sum - (current_prefix_sum + v)
			remaining_length = n - 1 - i
			
			if remaining_sum >= 0:
				rank += count_with_sum_math(remaining_length, remaining_sum, a)
		
		current_prefix_sum += current_val
		
	return rank





def str_to_vals(s):
	vals = []
	for i in s:
		vals.append(CHAR_INDEXES[i])
	return vals	
	

def unrank(seqRank, maxSym, seqLen):
	return unrank_combinatorial_sequence(seqRank, seqLen, maxSym)	
	#alpha = CHAR_CODES[:maxSym]
	#strSeq = unrank_combinatorial_sequence(seqRank, seqLen, alpha)
	#valSeq = str_to_vals(strSeq)
	#
	#return valSeq
	
def rank(seq, maxSym):
	#alpha = CHAR_CODES[:maxSym]
	#alphaSeq = []
	#for s in seq:
	#	alphaSeq.append(CHAR_CODES[s])
	rank = get_combinatorial_rank(seq, maxSym)
	return rank