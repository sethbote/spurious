import ROOT

f = ROOT.TFile("~/Desktop/ATLAS/ggf/tmva_output.root")

print(type(Tree))
eee






# #Open ROOT file and get the tree
# f = ROOT.TFile("~/Desktop/ATLAS/ggf/tmva_output.root")
# tree = f.Get("TestTree")

# #Create histograms
# h_signal = ROOT.TH1F("signal", "signal", 50, -1, 1)
# h_background = ROOT.TH1F("background", "background", 50, -1, 1)

# #Loop over events
# for entry in tree:
#     print()
#     # score = event.mva_score
#     # if event.isSignal:
#     #     h_signal.Fill(score)
#     # else:
#     #     h_background.Fill(score)

# #Normalize hists
# h_signal.Scale(1 / h_signal.Integral())
# h_background.Scale(1 / h_background.Integral())

# #Set styles
# h_signal.SetLineColor(ROOT.kRed)
# h_signal.SetLineWidth(2)
# h_background.SetLineColor(ROOT.kBlue)
# h_background.SetLineWidth(2)

# #Draw overlay
# c1 = ROOT.TCanvas("c1", "MVA Output Overlay", 800, 600)
# h_signal.Draw()
# h_background.Draw("SAME")

# #Add legend
# legend = ROOT.TLegend(0.7, 0.7, 0.9, 0.85)
# legend.AddEntry(h_signal, "Signal", "l")
# legend.AddEntry(h_background, "Background", "l")
# legend.Draw()

# c1.Update()
# c1.SaveAs("mva_overlay.png")