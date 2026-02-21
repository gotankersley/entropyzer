from math import factorial, comb, gcd
from functools import lru_cache
from functools import cmp_to_key #https://wiki.python.org/moin/HowTo/Sorting/
from sys import setrecursionlimit
import numpy as np
from fractions import Fraction
from numpy.polynomial.polynomial import polypow,polymul

#Set Part canonical order: First element of each set, (each set is already assumed to be ordered within itself)
def setPartCompare(a, b):	
	if a[0] > b[0]: return 1
	elif a[0] < b[0]: return -1
	else: return 0	
	
	

	


	

def seq_to_set_part(symSeq, symCount):
	setPart = []	
	for i in range(symCount):
		setPart.append([])
			
	for pos in range(len(symSeq)):
		sym = symSeq[pos]
		setPart[sym].append(pos)
		
	#Sort in canonical order
	return sorted(setPart, key=cmp_to_key(setPartCompare))		

def rgf_to_set_part(rgf):
	"""
	Convert an RGF list (1-based labels) into a set-partition
	represented as a list of blocks (each block is a list of element indices).
	
	Example:
		[1,1,2,2] -> [[0,1],[2,3]]
	"""
	blocks = {}
	for idx, label in enumerate(rgf):
		blocks.setdefault(label, []).append(idx)
	# return blocks in label order
	return [blocks[k] for k in sorted(blocks)]


def set_part_to_rgf(setPart):#, n=None):
	"""
	Convert a set-partition (list of blocks) into an RGF list (1-based labels).
	Each block is a list of element indices.
	
	Example:
		[[0,1],[2,3]] -> [1,1,2,2]
	"""
	#if n is None:
	n = sum(len(block) for block in setPart)
	rgf = [0] * n
	for label, block in enumerate(setPart, start=1):
		for idx in block:
			rgf[idx] = label
	return rgf

setrecursionlimit(20000) # Increase recursion depth for deep DP trees (necessary for large N)
@lru_cache(None)
def stirling2MaxLessThanRecur(n, k, m):
    """
    Recursive solution with memoization. 
    State is preserved across different calls via lru_cache.
    """
    # Base cases
    if k == 0:
        return 1 if n == 0 else 0
    if n == 0:
        return 0
    if k > n: # Impossible to have more blocks than items
        return 0
    
    # Optimization: If m is large enough (m >= n), this reduces to 
    # standard Stirling numbers of the second kind.
    # (Optional: insert standard Stirling recurrence here for speedup)
	
    total = 0
    # The summation loop: S(n, k) = Sum( C(n-1, j-1) * S(n-j, k-1) )
    # We iterate j from 1 to min(m, n - (k-1))
    # Note: n - j must be >= k - 1 (must have enough items left for remaining blocks)
    upper_bound = min(m, n - k + 1) + 1
    
    for j in range(1, upper_bound):
        # Recursively call and utilize the cache
        total += comb(n - 1, j - 1) * stirling2MaxLessThanRecur(n - j, k - 1, m)
        
    return total
	
		
def stirling2MaxLessThan(n, k, m):
    """
    Computes result using polynomial exponentiation.
    Best when N is large and K is small.
    Requires numpy.
    """
    if k > n: return 0 # Optimization: min size is 1
    elif m <= 0: return 0
	
    # 1. Create coefficients for polynomial B(x) = x/1! + x^2/2! + ... + x^m/m!
    # Array index i corresponds to power x^i
    coeffs = [Fraction(0)] * (m + 1)
    fact = 1
    for i in range(1, m + 1):
        fact *= i
        coeffs[i] = Fraction(1, fact)
    
    # 2. Compute B(x)^k using numpy's polynomial power
    # We strip the leading zero for calculation to keep array size manageable
    # B(x) = x * (1/1! + ... )    
    base_poly = np.array(coeffs[1:]) 
    
    # Polynomial power: this performs convolution
    # We only need up to power N (actually N-K because we factored out x^k)
    # However, standard numpy power might compute full size.
    from numpy.polynomial.polynomial import polypow
    res_poly = polypow(base_poly, k)
    
    # 3. Extract coefficient
    # We factored out x^k, so coefficient for x^n is at index n - k
    target_idx = n - k
    
    if target_idx < 0 or target_idx >= len(res_poly):
        return 0
        
    val = res_poly[target_idx]
    
    # 4. Multiply by n! / k!
    # Note: Using float math for large factorials loses precision. 
    # If exact integers are required for huge N, strict int-math or Approach 1 is better.
    return int(round(val * factorial(n) / factorial(k)))
	
def stirling2MaxLessThanScale(n, k, m):	
	# 1. Define the Scaling Factor (Common Denominator)
	# We multiply the polynomial B(x) by m! to clear all fractions.
	scale_factor = factorial(m)

	# 2. Generate Integer Coefficients
	# Original: 1.0 / i!
	# Symbolic: m! / i!	 (This is always an integer)
	coeffs = [0] * (m + 1)
	fact = 1
	for i in range(1, m + 1):
		fact *= i
		coeffs[i] = scale_factor // fact  # Integer division

	# 3. Create the Polynomial with Object Type
	# We must use dtype=object so NumPy uses Python's infinite-precision integers
	# instead of standard C-types like int64 or float64.
	base_poly = np.array(coeffs[1:], dtype=object)

	# 4. Compute the Power
	# This results in a polynomial with massive integer coefficients
	res_poly = polypow(base_poly, k)

	# --- Final Calculation Step ---
	# To get the final Stirling number, we must extract the specific coefficient
	# and reverse the scaling we applied earlier.

	# We need the coefficient for x^(n-k)
	target_idx = n - k

	if 0 <= target_idx < len(res_poly):
		val_int = res_poly[target_idx]
		
		# Mathematical Correction:
		# We scaled the base polynomial by m!, so the result is scaled by (m!)^k.
		# Formula: S = (val_int * n!) / (k! * (m!)^k)
		
		numerator = val_int * factorial(n)
		denominator = factorial(k) * (scale_factor ** k)
		
		result = numerator // denominator # Exact integer division
	else:
		result = 0

	return result
	
#This calculates the Stirling2 number of set-parts with n elements, k parts, and having a max part size that is exactly m
def stirling2Max(n, k, m):
	return stirling2MaxLessThan(n, k, m) - stirling2MaxLessThan(n, k, m-1)
	
#This calculates the Stirling2 number of set-parts with n elements, k parts, and having a max part size that is exactly m, and has an initial part size of r
def stirling2MaxR(n, k, m, r):
	if r == m:
		#TODO - For some reason this is the total minus all the other ones
		total = stirling2Max(n, k, m)
		previousSum = 0
		for i in range(1, r):
			previousSum += stirling2MaxR(n, k, m, i)
		return total-previousSum		
	else: 
		#print(f"comb({n-1},{r-1})*s2m({n-r},{k-1}, {m})")
		return comb(n-1,r-1)*(stirling2MaxLessThan(n-r,k-1, m) - stirling2MaxLessThan(n-r,k-1, m-1))

def stirling2MaxR2(n, k, m, r):
	if r == m:
		#TODO - For some reason this is the total minus all the other ones
		total = stirling2Max(n, k, m)
		previousSum = 0
		for i in range(1, r):
			previousSum += stirling2MaxR2(n, k, m, i)
		return total-previousSum		
	else: 
		return comb(n-1,r-1)*(stirling2MaxLessThan(n-r,k-1, m) - stirling2MaxLessThan(n-r,k-1, m-1))

	
def getSizeOfLargestPart(setPart):
	largestPart = -1
	for p in setPart:
		largestPart = max(largestPart, len(p))
	return largestPart
	

def rank_rgf(rgf, k): #Reverse
    """
    Ranks an RGF into exactly k parts by iterating backwards.
    Generates the Stirling table rows on the fly to save memory.
    """
    n = len(rgf)
    
    # 1. Pre-calculate prefix maximums (Forward Pass)
    # We need to know the max value seen *before* index i.
    # prefix_max[i] = max(rgf[0]...rgf[i])
    prefix_max = [1] * n
    current_max_val = 1
    for i in range(1, n):
        if rgf[i] > current_max_val:
            current_max_val = rgf[i]
        prefix_max[i] = current_max_val
        
    # 2. Rank Backwards (Reverse Pass)
    # Initialize the table row for Length 0.
    # Base case: table[0][k] = 1 (valid only if we already have k blocks)
    row = [0] * (k + 2)
    row[k] = 1
    
    rank = 0
    
    # Iterate from the last element (n-1) down to the second element (1)
    for i in range(n - 1, 0, -1):
        # The max value existing in the prefix before this digit
        p_max = prefix_max[i-1] 
        digit = rgf[i]
        
        # Calculate rank contribution using the CURRENT table row
        # This row corresponds strictly to the suffix length we are at.
        if digit == p_max + 1:
            # We picked a new block, skipping 'p_max' existing-block options
            rank += p_max * row[p_max]
        else:
            # We picked an existing block, skipping 'digit-1' options
            rank += (digit - 1) * row[p_max]
            
        # 3. Generate the next table row on the fly
        # We only need to do this if we aren't at the very end of the loop
        if i > 1:
            new_row = [0] * (k + 2)
            for m in range(1, k + 1):
                # Recurrence: S(len, m) = m*S(len-1, m) + S(len-1, m+1)
                new_row[m] = (m * row[m]) + row[m+1]
            row = new_row
            
    return rank

def unrank_rgfOld(rank, n, k):
	"""
	Converts a rank back into an RGF of length n with exactly k parts.
	"""
	table = generate_k_table(n, k)
	rgf = [1] * n
	current_max = 1
	
	current_rank = rank
	
	for i in range(1, n):
		rem_len = n - 1 - i
		
		# Calculate the "weight" (number of possibilities) if we join an existing block
		weight_stay = table[rem_len][current_max]
		
		# Total possibilities covered by joining ANY existing block (1..current_max)
		count_stay = current_max * weight_stay
		
		if current_rank < count_stay:
			# The rank falls within the "join existing block" range.
			# Determine exactly which block index (1..current_max)
			val = (current_rank // weight_stay) + 1
			rgf[i] = val
			current_rank = current_rank % weight_stay
		else:
			# The rank is beyond the "join existing" range, so we must start a new block.
			rgf[i] = current_max + 1
			current_rank -= count_stay
			current_max += 1
			
	return rgf


def get_nth_row(n, k):
    """
    Helper: Computes only the N-th row of the Stirling table 
    (partition into max k parts). Space: O(K).
    """
    # Initialize for length 0
    row = [0] * (k + 2)
    row[k] = 1 # Base case: 0 length valid only if we already have k parts
    
    # Iterate forward to build up to row n
    for length in range(1, n + 1):
        new_row = [0] * (k + 2)
        for m in range(1, k + 1):
			
            # Standard Recurrence: S(L, m) = m*S(L-1, m) + S(L-1, m+1)
            new_row[m] = (m * row[m]) + row[m+1]
        row = new_row
        
    return row

def unrank_rgf(rank, n, k): #_memory_optimized
    """
    Unranks an RGF using O(K) space by inverting the Stirling recurrence 
    on the fly.
    """
    rgf = [1] * n
    
    # 1. Start with the row for length (n-1)
    # This is the most expensive part: O(N*K) time, but only O(K) space.
    current_row = get_nth_row(n - 1, k)
    
    current_rank = rank
    current_max = 1
    
    # 2. Iterate forward to generate the sequence
    for i in range(1, n):
        # The 'current_row' currently holds values for rem_len = n - 1 - (i-1)
        # We need it to be accurate for rem_len = n - 1 - i. 
        # Actually, let's trace:
        # i=1, rem_len=n-2. We passed in row for n-1. 
        # Wait, the table index is usually 'remaining length'.
        # For i=1, we look at remaining length n-2. 
        # So we actually need to 'downgrade' the row BEFORE we use it?
        # Let's look at standard unrank: 
        # i=1, rem_len = n-2. We access table[n-2].
        # So yes, we need to downgrade the n-1 row to n-2 immediately, 
        # OR passed in n-1 was the 'previous' state?
        
        # Let's align with the recurrence:
        # The decision at index 'i' looks at the FUTURE (rem_len).
        # At i=1, we have n-2 steps left. We need row (n-2).
        
        # Inverting the row:
        # We have row L (current_row). We want row L-1 (prev_row).
        prev_row = [0] * (k + 2)
        
        # We must iterate m from k down to 1 to solve dependencies
        # S(L-1, m) = (S(L, m) - S(L-1, m+1)) / m
        for m in range(k, 0, -1):
            val_above = current_row[m]
            val_next_col = prev_row[m+1] # We just computed this in previous iter
            
            # Integer division is safe here due to Stirling properties
            prev_row[m] = (val_above - val_next_col) // m
            
        # Update our current reference to this new smaller row
        current_row = prev_row
        
        # Now current_row corresponds to the correct 'rem_len' for this step
        weight_stay = current_row[current_max]
        count_stay = current_max * weight_stay
        
        if current_rank < count_stay:
            # Stay with existing block
            rgf[i] = (current_rank // weight_stay) + 1
            current_rank = current_rank % weight_stay
        else:
            # Create new block
            rgf[i] = current_max + 1
            current_rank -= count_stay
            current_max += 1
            
    return rgf
	

def gen_coeffs(m):
	# Create coefficients for polynomial B(x) = x/1! + x^2/2! + ... + x^m/m!
	# Array index i corresponds to power x^i
	coeff_nums = [1] * m
	coeff_dens = [0] * m
	fact = 1
	for i in range(0, m):
		fact *= (i+1)		
		coeff_dens[i] = fact
	#return coeff_nums[1:], coeff_dens[1:] #We don't need the first ones	
	return coeff_nums, coeff_dens 

	
def stirling2_max_less_than_poly(n, k, m, r=1):
	"""
	Computes S_{<=m}(n, k) with the constraint that the 
	block containing the last element has size >= r.
	
	Parameters:
		n (int): Number of items
		k (int): Number of blocks
		m (int): Max block size
		r (int): Min size of the initial block (default 1)
	"""
	# --- Edge Cases ---
	if k < 0 or k > n: return 0
	if n == 0: return 1 if k == 0 else 0
	if k == 0: return 0 # n > 0 here
	if r > m: return 0
	
	# 1. Create Base Polynomial P(x) (shifted)
	# P_shifted corresponds to 1/1! + x/2! + ... + x^(m-1)/m!
	# This represents P(x)/x.
	coeffs_P = [0.0] * m
	coeffs_Q_prime = [0.0] * m
	fact = 1
	prevFact = 1
	for i in range(0, m):
		fact *= (i+1)
		coeffs_P[i] = 1.0 / fact
		
		if i >= r - 1:
			coeffs_Q_prime[i] = 1.0 / prevFact
		prevFact = fact
	
	P_shifted = np.array(coeffs_P)
	Q_prime = np.array(coeffs_Q_prime)
	
	# 2. Create Special Derivative Polynomial Q'(x)
	# Q'(x) = sum_{j=r}^m x^{j-1} / (j-1)!
	# We need an array where index p corresponds to power x^p
	# The powers range from r-1 to m-1.
	
	
	# We can reuse factorials logic or compute on fly
	# We need 1/(p)! for p in range [r-1, m-1]
	#fact = 1
	#for i in range(0, m):
	#	# p corresponds to power x^p, which comes from term x^{p+1}/(p+1)! ? 
	#	# No, Q' terms are x^{j-1}/(j-1)!. 
	#	# So index p corresponds to j-1 => j = p+1.
	#	# Factorial required is p!
	#	if i == 0: fact = 1
	#	else: fact *= i
	#	
	#	# Check if this power is valid (r-1 <= p <= m-1)
	#	if i >= r - 1:
	#		coeffs_Q_prime[i] = 1.0 / fact
			
	
	
	# 3. Compute P(x)^(k-1)
	# Since P(x) = x * P_shifted(x), 
	# P(x)^(k-1) = x^(k-1) * (P_shifted)^(k-1)
	if k == 1:
		# P^0 is 1. P_shifted_pow is identity [1]
		P_shifted_pow = np.array([1.0])
	else:
		P_shifted_pow = polypow(P_shifted, k - 1)

	# 4. Multiply Q' * P_shifted^(k-1)
	# The total polynomial we have now is Q'(x) * (P(x)/x)^(k-1)
	# = Q'(x) * P(x)^(k-1) * x^{-(k-1)}
	# The actual product Q'(x) * P(x)^(k-1) is Res_Poly * x^{k-1}
	Res_Poly = polymul(Q_prime, P_shifted_pow)
	
	# 5. Extract Coefficient
	# We want coeff of x^{n-1} in (Q' * P^{k-1}).
	# Our Res_Poly represents (Q' * P^{k-1}) / x^{k-1}.
	# So we want coeff of x^{n-1 - (k-1)} = x^{n-k} in Res_Poly.
	
	target_idx = n - k
	
	if target_idx < 0 or target_idx >= len(Res_Poly):
		return 0
		
	val = Res_Poly[target_idx]
	
	# 6. Final Calculation
	# Result = val * (n-1)! / (k-1)!
	# We use integer arithmetic for the factorials to maintain precision
	numerator = val * factorial(n - 1)
	denominator = factorial(k - 1)
	
	return int(round(numerator / denominator))

def stirling2_max_initial_gt(n, k, m, r):	
	return stirling2_max_less_than_poly(n, k, m, r+1) - stirling2_max_less_than_poly(n, k, m-1, r+1)

def stirling2_max_initial_ge(n, k, m, r):	
	return stirling2_max_less_than_poly(n, k, m, r) - stirling2_max_less_than_poly(n, k, m-1, r)
	
def stirling2_max_gt(n, k, mHi, mLo):	
	return stirling2MaxLessThan(n, k, mHi) - stirling2MaxLessThan(n, k, mLo)			