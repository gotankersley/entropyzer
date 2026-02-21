def seq_to_mtf(seq):
	queue = []
	mtf = []
	largest = max(seq)+1 
	
	for i in range(largest): #Populate queue with index locations
		queue.append(i)
		
	for s in seq:			
		m = queue.index(s)
		mtf.append(m)
		if m != 0: #Update queue
			queue = [queue[m]]+queue[:m]+queue[m+1:] #use array splicing to move-to-front: element-m + elements-before-m + elements-after-m														
		
	return mtf
	
def mtf_to_seq(mtf):
	queue = []
	seq = []
	largest = max(mtf)+1	
	for i in range(largest): #Populate queue with index locations
		queue.append(i)
		
	for m in mtf:		
		seq.append(queue[m])
		if m != 0: #Update queue
			queue = [queue[m]]+queue[:m]+queue[m+1:] #use array splicing to move-to-front: element-m + elements-before-m + elements-after-m								
		
	return seq