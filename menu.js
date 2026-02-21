window.MODE_FREQ = 0;
window.MODE_SEQ = 1;
const VIEW_MODES = {Frequency:MODE_FREQ, Sequence:MODE_SEQ};

//Struct MenuProperties
function MenuProperties() {
	

	//Options
	this.printSeq = false;
	this.verifyTransform = false;
		
	//Root menu
	this.View = MODE_FREQ;

    
}
//End struct MenuProperties

//Class MenuManager
export function MenuManager() {
	
	this.properties = new MenuProperties();
	this.rootMenu = new dat.GUI();	
	
	
	//Options
	var optionsMenu = this.rootMenu.addFolder('Options');	
	optionsMenu.add(this.properties, 'printSeq');
	optionsMenu.add(this.properties, 'verifyTransform');
	
	
	
	window.viewModeController = this.rootMenu.add(this.properties, 'View', VIEW_MODES).onChange(function(val) { 
		var mode = parseInt(val);
		var uiModeLabel = document.getElementById('uiModeLabel');
		var labelVal = uiModeLabel.innerHTML;
		if (mode == MODE_FREQ) uiModeLabel.innerHTML = '[Frequency]';
		else if (mode == MODE_SEQ) uiModeLabel.innerHTML = '[Sequence]';
		
		window.btnRender.click();
	});		
}



var menuManager = new MenuManager();
window.menu = menuManager.properties;
