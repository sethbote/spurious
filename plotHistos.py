#We want to get the background estimation from our data. To do this, we visually examine llyy_res_mH_Za_NOSYS to see what region we should exclude so
#that we do not include data in our background estimation. If you simply look at the plot for mH, you see that there are ~2e7 events with a mean of
#-51.01. This indicates that we are including data in this selection that should not be included. Taking a look at llyy_isResolved_Event_NOSYS and
#llyy_isMerged_Event_NOSYS, we can see that in the case of the resolved events, there are ~2e7 data points. Most of them have a value of 0, which
#means that they do not meet the criteria to be resolved, but the mean is not zero, so not ALL of them fail this criteria. There then must be SOME
#resolved data points. These are the ones that we want. Please note that each data point has a value of either 0 or 1. 0 indicates a data point that
#does not meet the criteria to be resolved, while a value of 1 indicates that it does meet these criteria. Note that just because a data point has a 
#value of 0 here does not necessarily mean it meets the criteria to be merged; there are some points that are neither resolved nor merged.
#We want to see what selection criteria will yield a value for mH that we know to be true, ~125GeV, so we know that we are excluding signal data from
#our background estimation. Let's try something: We want to draw llyy_res_mH_Za_NOSYS with selection criteria that will yield the correct mass for the
#Higgs boson. so, we start with the base command

#AnalysisMiniTree->Draw("llyy_res_mH_Za_NOSYS")

#This gives us an obviously incorrect mass of -51.01GeV. To rectify this, we apply our selection criteria.
#The Draw() command has different perameters. You can apply multiple selection criteria if you want;
#AnalysisMiniTree->Draw("[What you want to draw]","[Criteria 1]","[Criteria 2]",...)
#So, let's begin with drawing only the data points for mH that pass the isResolved criteria with the command

#AnalysisMiniTree->Draw("llyy_res_mH_Za_NOSYS","llyy_isResolved_Event_NOSYS")

#This changes the histogram, but it's not really what we want. It looks like we need to apply further selection criteria.
#We can do this by assigning weights to each data point based on whether it has this isResolved criteria. Since isResolved is a boolean, every event
#for which it is true will have a value of 1, and every event for which it is false will have a value of 0. Therefore, if we multiply the value of each
#event when plotting it by this boolean, all of the events which are not resolved will not be plotted, since they are multiplied by 0. So, we rephrase the
#command as such (dividing by 1000 to translate from MeV->GeV):

#AnalysisMiniTree->Draw("llyy_res_mH_Za_NOSYS","llyy_isResolved_Event_NOSYS*(llyy_res_mH_Za_NOSYS/1000)")

#So, from this we can see that the vast majority of our signal for mH is between 110-140GeV. So, we can apply a selection to exclude this region from our
#background, so we don't accidentally include signal data.
#We want to pick a background that is very easy to distinguish from the sinal for this purpose. The Z->ll signal is hard to separate from its background, while
#the a->yy is much easier, so we will use this. We therefore apply our selection criteria to this graph using the data from the mH to get the command
#AnalysisMiniTree->Draw("llyy_res_myy_NOSYS/1000>>h()50,0,50","llyy_isResolved_Event_NOSYS*(llyy_res_mH_Za_NOSYS/1000>140 || llyy_res_mH_Za_NOSYS/1000<110)")
#where we pipe the output from this into a histogram named "h" with 50 bins from 0 to 50 using ">>h(50,0,50)"

#We can then see that we should iterate through every event, and plot its attributes if it satisfies the "isResolved" condition. The following python script will
#achieve this by first defining the selection criteria and applying them to every event of every variable in the AnalysisMiniTree of every year's data whose 
#isResolved condition is true. These will all be saved to the same histogram across years to get the most complete picture of the data as possible. These histograms
#will then be saved, and our background estimation obtained from the final data.

#Import packages
import os
import ROOT
import glob
import math
import yaml
import runpy

minGeV = 1.5
maxGeV = 50

#Open and extract settings from config file
def load_config(yaml_file="config.yaml"):
    with open(yaml_file) as f:
        return yaml.safe_load(f)
    
config = load_config()

BASE_DIR = config["base_dir"]
ROOT_OUTPUT = config['root_output']
TEXT_OUTPUT = config['text_output']
MYY = config['myy']
MH = config['mH']
ISRESOLVED = config['criteria_isResolved']
TOTAL = config['criteria_total']
XYY = config['xyy']
PHLOOSE = config['ph_loose']
PHLOOSE2 = config['ph_loose_2']
DRYY = config['dRyy']

#Set to batch mode (no graphics)
ROOT.gROOT.SetBatch(True)

#Initialize the one histogram everything will be plotted on
hist = ROOT.TH1F(f"myy", f"myy", 160, minGeV, maxGeV)
histmH = ROOT.TH1F(f"mH", f"mH", 160, 100, 200)
hist.Sumw2()

#Specify the path where the data is stored
path = BASE_DIR

#Extract the file paths for every single file in each subdirectory, saving them to one list
files = glob.glob(path + '*/*', recursive = True)

#Clear text file
open(TEXT_OUTPUT, 'w').close()

#Iterate over each file in the list
for i in range(0, len(files)):
    print("OVERALL PROGRESS: " + str( ((i / len(files)) * 100) ) + " %")
    #Attempt to open the file; if it fails, print an error and exit the loop
    try:
        currentFile = ROOT.TFile.Open(f'{files[i]}')
    except:
        print("Failed to open file", i)
        continue

    #Set the TTree name
    tree  = currentFile.Get("AnalysisMiniTree")

    #Attempt to extract the 'llyy_res_myy_NOSYS' attribute; if it fails, print an error and exit the loop. Otherwise, print
    #a notification containing the file number and number of entries in the current histogram, then continue with histogram generation
    try:
        getattr(tree, MYY)
    except:
        print("NO MASS DATA IN FILE", i)
        continue
    else:
        print("GENERATING HISTOGRAM FOR FILE", i)
        print("TOTAL ENTRIES:", tree.GetEntries())

        #If the previous check is passed without errors, each entry in the tree is iterated over
        for entry in range(int(tree.GetEntries())):
            #Print the progress towards completion for every 10 entries
            if not (entry % 5000):
               print("file progress:", (entry / tree.GetEntries()) * 100, "%")

            #Get the current entry, get the 'llyy_res_myy_NOSYS' value for this entry, then divide by 1000 for MeV->GeV
            tree.GetEntry(entry)
            val = getattr(tree, MYY)
            mH = getattr(tree, MH)
            val /= 1000
            mH /= 1000

            #If the current event is resolved, and if it lies outside of the range 110-140GeV, it is added to the histogram
            # if(getattr(tree, ISRESOLVED) == 0):
            #     continue
            # if( ((getattr(tree, MH) / 1000) < 140) and ((getattr(tree, MH) / 1000) > 110)):
            #     continue
            if not( (getattr(tree, ISRESOLVED) == 1) and (getattr(tree, XYY) > 0.96) and (getattr(tree, XYY) < 1.2) 
               and ( (getattr(tree, PHLOOSE) and getattr(tree, DRYY) > 0.22) or (getattr(tree, DRYY) < 0.22 and getattr(tree,PHLOOSE2)) )
               and ( ((getattr(tree, MH) / 1000) < 110) or ((getattr(tree, MH) / 1000) > 140) )
               ):
                continue
            # if not( (mH > 140) and (mH < 160) ):
            #     continue

            #Add the current value to the histogram
            hist.Fill(val, 1)
            histmH.Fill(mH, 1)

            #Save data to text file
            try:
                with open(TEXT_OUTPUT, "a") as f:
                    print(val, file = f)
            except:
                print("ERROR WRITING TO FILE")

    #No matter what happens with the exception handling for each case, after it is done, close the file
    finally:
        currentFile.Close()

#Define the output file and filling perameter
fOut = ROOT.TFile(ROOT_OUTPUT, "RECREATE")

#Write the histogram to the file
hist.Write()
histmH.Write()

#Print a notification that the process is complete
print("PROCESS COMPLETE: FIND HIST AT OUTPUT FILE 'output.root'")

### TO DO ###
# - Use script w/ config file, & get the same for z->yy

#Curve fitting
try:
    runpy.run_path(path_name = 'tempFit.py')
except:
    print("TEMPFIT SCRIPT NOT AVAILABLE!")