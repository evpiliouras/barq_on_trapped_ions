import pygsti
from pygsti.protocols import StandardGST, ProtocolData
from pygsti.processors import CliffordCompilationRules as CCR


def prepare_protocol_and_data(edesign_dir, data_filename):

    edesign = pygsti.io.read_edesign_from_dir(edesign_dir)
    data = pygsti.io.read_dataset(data_filename)
    data = ProtocolData(edesign, data)
    protocol = StandardGST(['CPTPLND'], verbosity=1, badfit_options={
                            'threshold': 0,
                            'actions': ['wildcard1d']})

    return protocol, data


def run_gst(edesign_dir, data_filename, storedir_name):

    protocol, data = prepare_protocol_and_data(edesign_dir, data_filename)

    results = protocol.run(data)

    crf = results.estimates['CPTPLND'].add_confidence_region_factory(
                                            'stdgaugeopt', 'final')

    try:
        crf.compute_hessian()
        crf.project_hessian('intrinsic error')
    except Exception as e:
        print(e)

    results.write(storedir_name)


def make_rb_edesign_from_gst(edesign_dir, depths=[2,4,6,8,10,12], 
                             num_random_circuits=24, 
                             citerations=20):

    edesign = pygsti.io.read_edesign_from_dir(edesign_dir)

    compilations = {'absolute': CCR.create_standard(
        edesign.processor_spec, 'absolute', ('paulis', '1Qcliffords'), 
        verbosity=0),            
                    'paulieq': CCR.create_standard(
        edesign.processor_spec, 'paulieq', ('1Qcliffords', 'allcnots'), 
        verbosity=0)}


    rb_exp_design = pygsti.protocols.CliffordRBDesign(edesign.processor_spec, 
                                                      compilations, 
                                                      depths, 
                                                      num_random_circuits,
                                                      citerations=citerations)

    rb_exp_design.write('1Q_X_Y_Z_RB_design')


def simulate_rb(edesign_dir, mdl, num_samples):
    
    rb_edesign = pygsti.io.read_edesign_from_dir(edesign_dir)
    pygsti.io.write_empty_protocol_data('sim_rbdata', rb_edesign, 
                                        clobber_ok=True)
    pygsti.io.fill_in_empty_dataset_with_fake_data(
        'sim_rbdata/data/dataset.txt', mdl, num_samples=num_samples)

    rbdata =  pygsti.io.read_data_from_dir('sim_rbdata')
    protocol = pygsti.protocols.RB()
    results = protocol.run(rbdata)

    return results