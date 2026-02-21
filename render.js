const ZOOM_SCALE = 1.5;
const COLORS = [Desmos.Colors.BLUE, Desmos.Colors.RED, Desmos.Colors.ORANGE, Desmos.Colors.PURPLE, Desmos.Colors.GREEN]; 
var elt = document.getElementById('desmos');
var elt2 = document.getElementById('desmos2');

var options = { //Note: Some settings get erased by calling 'setBlank' below
	keypad:false,
	border:false,
	expressionsCollapsed:true,
	//expressions:false,
	//xAxisStep: 1,
	//yAxisStep: 1,
	//xAxisMinorSubdivisions:1,
	//yAxisMinorSubdivisions:1,		
};
var options2 = { //Note: Some settings get erased by calling 'setBlank' below
	keypad:false,
	border:false,
	expressions:false,
	//xAxisStep: 1,
	//yAxisStep: 1,
	//xAxisMinorSubdivisions:1,
	//yAxisMinorSubdivisions:1,		
};
var desmos = Desmos.GraphingCalculator(elt, options);
var desmos2 = Desmos.GraphingCalculator(elt2, options2);



window.renderDesmos = function(data) {	
	//console.log(data);
	desmos.setBlank(); //Note: We could potentially update by giving each expression an explicit ID, and not erase everything - not sure which is more performant
	desmos2.setBlank(); 
	
	desmos.updateSettings({ 
		xAxisStep: 1,
		yAxisStep: 1,
		xAxisMinorSubdivisions:1,
		yAxisMinorSubdivisions:1,		
	});	
	
	desmos2.updateSettings({ 
		xAxisStep: 1,
		yAxisStep: 1,
		xAxisMinorSubdivisions:1,
		yAxisMinorSubdivisions:1,		
	});	

	var maxCost = 0;
	var minCost = 10000;
	var largestH = 0;
	var largestW = 0;
	
	//Base Sequences
	var seqs = data.seqs;
	for (var i = 0; i < seqs.length; i++) {
		var seq = seqs[i];
		var i1 = i+1;
		largestW = Math.max(seq.w, largestW);
		largestH = Math.max(seq.h, largestH);
		desmos.setExpression({			
			latex: '(-1,0)',
			color: Desmos.Colors.GREEN,
			showLabel: true,
			label:'Base ' + i1,
		});	
		desmos.setExpression({
			//id: 'baseFreq',
			type: 'table',
			columns: [
				{				
					latex: 'x',
					values: seq.x,
				},
				{
					latex: 'y',
					values: seq.y,
					color: Desmos.Colors.GREEN,	
					lines:true,
				},
			]
		});
		
		//Seq Bits	
		desmos2.setExpression({			
			latex: 'y=' + seq.bits,	
			color: Desmos.Colors.BLACK,		
		});
		
		desmos2.setExpression({
			//id: 'bits',
			latex: '(' + 0 + ',' + seq.bits + ')',
			color: Desmos.Colors.BLACK,
			showLabel: true,
			label:'Total Bits: ' + seq.bits,
		});
		
		//Seq Entropy
		desmos2.setExpression({			
			latex: 'y=' + seq.entropy,	
			color: Desmos.Colors.GREEN,		
		});
		desmos2.setExpression({
			//id: 'baseEntropy',
			latex: '(' + 0 + ',' + seq.entropy + ')',
			color: Desmos.Colors.GREEN,
			showLabel: true,
			label:'Base ' + i1 + ' Entropy: ' + seq.entropy,
		});
		
		//Seq Cost
		if (seq.cost) {
			desmos2.setExpression({			
				latex: 'y=' + seq.cost,	
				color: transColor,
			});
			desmos2.setExpression({			
				latex: '(' + i1 + ',' + seq.cost + ')',
				color: transColor,
				showLabel: true,
				label:seq.name + '-cost: ' + seq.cost,
			});
		}
		maxCost = Math.max(seq.bits, maxCost)
		minCost = Math.min(seq.entropy, minCost)

	}

	
	
	//Transforms
	var transforms = data.transforms;
	for (var t = 0; t < transforms.length; t++) {
		var trans = transforms[t];
		var transColor = COLORS[t%COLORS.length];		
		var t1 = t+1;
		desmos.setExpression({			
			latex: '(-1,' + t1 + ')',
			color: transColor,
			showLabel: true,
			label:trans.name,
		});	
		
		desmos.setExpression({			
			id: 'trans' + t,
			type: 'table',
			columns: [
				{				
					latex: 'x',
					values: trans.x,
				},
				{
					latex: 'y',
					values: trans.y,
					color: transColor,
					lines:true,
				},
			]
		});
		
		//Trans Entropy
		desmos2.setExpression({			
			latex: 'y=' + trans.entropy,	
			color: transColor,
		});
		desmos2.setExpression({			
			latex: '(' + t1 + ',' + trans.entropy + ')',
			color: transColor,
			showLabel: true,
			label:trans.name + '-entropy: ' + trans.entropy,
		});	
		
		
		//Trans Cost
		if (trans.cost) {
			desmos2.setExpression({			
				latex: 'y=' + trans.cost,	
				color: transColor,
			});
			desmos2.setExpression({			
				latex: '(' + t1 + ',' + trans.cost + ')',
				color: transColor,
				showLabel: true,
				label:trans.name + '-cost: ' + trans.cost,
			});
		}
		
		
	}
		
	
	
	//Set zoom scale
	desmos.setMathBounds({
		left: -1,
		right: ZOOM_SCALE*largestW,
		bottom: -1,
		top: ZOOM_SCALE*largestH,
	});
	
	
	desmos2.setMathBounds({
		left: -1,
		right: 4,
		bottom: minCost-10,
		top: maxCost+10,
	});
	
	//Serialize nodeEditor and update hash
	var editorStr = btoa(JSON.stringify(graph.serialize()));
	window.setHash(editorStr); //Overkill, but works
	
}