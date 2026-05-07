import array
import ROOT
import numpy as np

# c1 = ROOT.TCanvas("c1", "c1", 960, 540)
# c2 = ROOT.TCanvas("c2", "c2", 960, 540)

path = "/Users/seth/Desktop/ATLAS/HZaDatatoFits"
outdir = "/Users/seth/Desktop/ATLAS/HZaDatatoFits/fitHists/imgs/"

f1 = ROOT.TFile.Open("/Users/seth/Desktop/ATLAS/HZaDatatoFits/fitHists/mHbtwn140nd160.root")
hB = f1.Get("myy")
f2 = ROOT.TFile.Open("/Users/seth/Desktop/ATLAS/HZaDatatoFits/fitHists/mHgrtr160.root")
hSB = f2.Get("myy")

hB.Smooth(1)

term1 = "([0] / ( 1 + exp( (x - [1])/([2]) ) ))"
gaussterm2 = "(1 - [0])*exp(- ( ((x - [5])**2)/([3]) ) )"
term3 = "(exp((x)/1100000) - 1)"

background = f"(({term1} + {gaussterm2} + {term3}) * [4])"
signal = f"([7] / (((x - [6])**2) + (([7] / 2)**2)))"

fB = ROOT.TF1("fB",
    f"{background}",
    1.5, 35
)

fSB = ROOT.TF1("fSB",
    f"{background} + {signal}",
    1.5, 35
)

c1 = ROOT.TCanvas("Spurious", "Spurious", 10, 10, 1920, 1080)
c1.Divide(1, 2)

def simulFit(start, fin, c1):
    fB.SetParameters(0.95, 1, 0.5, 20, 1000, 25)
    #fB.SetParameters(0.99, 120.21, 0.74, 13.3)
    fB.SetParLimits(0, 0, 1)
    fB.SetParLimits(2, 0.01, 5)
    fB.SetParLimits(3, 1, 1000)
    fB.SetParLimits(4, 100, 100000)

    iparB = array.array('i', [0, 1, 2, 3, 4, 5])
    iparSB = array.array('i', [0, 1, 2, 3, 4, 5, 6, 7])

    # Create the GlobalCHi2 structure
    
    class GlobalChi2(object):
        def __init__(self, f1, f2):
            self._f1 = f1
            self._f2 = f2
    
        def __call__(self, par):
            # parameter vector is first background (in common 1 and 2) and then is
            # signal (only in 2)
    
            # the zero-copy way to get a numpy array from a double *
            par_arr = np.frombuffer(par, dtype=np.float64, count = 8)
    
            p1 = par_arr[iparB]
            p2 = par_arr[iparSB]
    
            return self._f1(p1) + self._f2(p2)


    
    # perform now global fit
    

    ROOT.Math.MinimizerOptions.SetDefaultMaxFunctionCalls(10000)

    wfB = ROOT.Math.WrappedMultiTF1(fB, 1)
    wfSB = ROOT.Math.WrappedMultiTF1(fSB, 1)
    
    opt = ROOT.Fit.DataOptions()
    rangeB = ROOT.Fit.DataRange()

    # set the data range
    rangeB.SetRange(start, fin)
    dataB = ROOT.Fit.BinData(opt, rangeB)
    ROOT.Fit.FillData(dataB, hB)
    
    rangeSB = ROOT.Fit.DataRange()
    rangeSB.SetRange(start, fin)
    dataSB = ROOT.Fit.BinData(opt, rangeSB)
    ROOT.Fit.FillData(dataSB, hSB)
    
    chi2_B = ROOT.Fit.Chi2Function(dataB, wfB)
    chi2_SB = ROOT.Fit.Chi2Function(dataSB, wfSB)
    
    globalChi2 = GlobalChi2(chi2_B, chi2_SB)
    
    fitter = ROOT.Fit.Fitter()
    
    Npar = 8
    #par0 = np.array([5, 5, -0.1, 100, 30, 10])
    par0 = np.array([0.95, 1.0, 0.5, 20, 1000, 25, 5, 35])

    # create before the parameter settings in order to fix or set range on them
    fitter.Config().SetParamsSettings(8, par0)

    # fix 5-th parameter
    #fitter.Config().ParSettings(4).Fix()

    # set limits on the third and 4-th parameter
    fitter.Config().ParSettings(0).SetLimits(0, 1)
    fitter.Config().ParSettings(3).SetLimits(0, 10000)
    fitter.Config().ParSettings(3).SetStepSize(5)
    
    fitter.Config().MinimizerOptions().SetPrintLevel(0)
    fitter.Config().SetMinimizer("Minuit2", "Migrad")
    
    # we can't pass the Python object globalChi2 directly to FitFCN.
    # It needs to be wrapped in a ROOT::Math::Functor.
    globalChi2Functor = ROOT.Math.Functor(globalChi2, 8)
    
    # fit FCN function
    # (specify optionally data size and flag to indicate that is a chi2 fit)
    fitter.FitFCN(globalChi2Functor, 0, dataB.Size() + dataSB.Size(), True)
    result = fitter.Result()
    result.Print(ROOT.std.cout)
    
    
    c1.cd(1)
    ROOT.gPad.SetLogy(1)
    ROOT.gStyle.SetOptFit(1111)
    
    fB.SetFitResult(result, iparSB)
    fB.SetRange(rangeSB().first, rangeSB().second)
    fB.SetLineColor(ROOT.kBlue)
    hB.GetListOfFunctions().Add(fSB)
    hB.Draw()



    c1.cd(2)
    ROOT.gPad.SetLogy(2)
    fSB.SetFitResult(result, iparB)
    fSB.SetRange(rangeB().first, rangeB().second)
    fSB.SetLineColor(ROOT.kRed)
    hSB.GetListOfFunctions().Add(fB)
    hSB.Draw()
    fSB.Draw("same")



#Define the scaling for bin width as a function of x
def binWidthFunc(x):
    return ( (0.1 * x) + 1 )

xmin = 1.5
xmax = 35
xvals = []
yvals = []
npoints = 99
masswindow = 10

for i in range(0, npoints):
    x = xmin + (i * ((xmax - xmin) / npoints) )

    masswindow = binWidthFunc(x)
    print(masswindow)

    fB = ROOT.TF1("fB",
        f"{background}",
        1.5, 35
    )

    fSB = ROOT.TF1("fSB",
        f"{background} + {signal}", 
        1.5, 35
    )


    fSB.SetLineColor(ROOT.kBlue)
    simulFit(x - (masswindow / 2), x + (masswindow / 2), c1)
    fSB.Draw("same")
    y =  fSB.Integral(x - (masswindow / 2), x + (masswindow / 2)) - fB.Integral(x - (masswindow / 2), x + (masswindow / 2))
    xvals.append(x)
    yvals.append(y)

c1.SaveAs("combinedFit.png")



c2 = ROOT.TCanvas("Spurious", "Spurious", 10, 10, 1920, 1080)
c2.cd()
graph = ROOT.TGraph(npoints)
graph.SetTitle("Rolling Integral Difference")

for i in range(npoints):
    graph.SetPoint(i, xvals[i], yvals[i])

graph.SetLineColor(ROOT.kBlack)
graph.SetLineWidth(3)
graph.SetMarkerColor(ROOT.kRed)
graph.SetMarkerSize(5)
graph.Draw("ALP")

c2.SaveAs("intDiff.png")



#signal only for top histo




        
#input("Press Enter to exit...")

#(Opt 2) Simultaneously fitting the background function in the >160 and 140-160 regions:
# Still start by smoothing 140-160 background hist, but then fit the same background function form with the same parameters except normalization
# The function minimizes the total ChiSq while trying to fit both simultaneously 

#Fit the full range of both histograms, where the >160 is the bckg, and the 140-160 is bckg+bw; this is the fit for the full range

#Then, for the sliding range, fit the >160 (bckg) for the full range but the 140-160 (bckg + bw) for whatever window we are working in, still fitting simultaneously
#Signal is extracted for each window.