import amrexfield as ax

def _ba2d():
    return ax.BoxArray([ax.Box((0, 0), (3, 3)), ax.Box((4, 0), (7, 3))])

def _mf(ncomp=2, ngrow=1):
    ba = _ba2d()
    dm = ax.DistributionMapping().round_robin(ba.size(), 2)
    return ax.MultiFab(ba, dm, ncomp, ngrow)

def test_box_length_and_num_pts():
    b = ax.Box((0, 0, 0), (7, 15, 3))
    assert b.length() == (8, 16, 4) and b.length(1) == 16
    assert b.num_pts() == 512 and b.ok() and b.cell_centered()

def test_index_type_and_convert():
    b = ax.Box((0, 0), (3, 3))
    n = b.surrounding_nodes()
    assert n.big_end == (4, 4) and n.index_type().node_centered()
    assert n.enclosed_cells() == b
    d0 = b.surrounding_nodes(0)
    assert d0.big_end == (4, 3) and d0.index_type().ix_type(0) == ax.NODE
    assert d0.index_type().ix_type(1) == ax.CELL
    t = ax.IndexType.cell(2); t.set_type(1, ax.NODE)
    assert not t.cell_centered() and t.node_centered(1) and not t.node_centered()

def test_box_grow_shift_contains():
    b = ax.Box((2, 2), (5, 5))
    assert b.grow(1) == ax.Box((1, 1), (6, 6))
    assert b.grow(2, d=0) == ax.Box((0, 2), (7, 5))
    assert b.grow_lo(1) == ax.Box((2, 1), (5, 5))
    assert b.grow_hi(0, 3) == ax.Box((2, 2), (8, 5))
    assert b.shift(0, -2) == ax.Box((0, 2), (3, 5))
    assert b.contains((3, 4)) and not b.contains((6, 4))
    assert b.contains(ax.Box((3, 3), (4, 4))) and not b.contains(ax.Box((3, 3), (6, 4)))

def test_box_refine_coarsen():
    b = ax.Box((0, 0), (7, 7))
    assert b.refine(2) == ax.Box((0, 0), (15, 15))
    assert b.refine(2).coarsen(2) == b
    nb = ax.Box((0, 0), (8, 9), ax.IndexType.node(2))
    assert nb.refine(2) == ax.Box((0, 0), (16, 18), ax.IndexType.node(2))
    assert nb.coarsen(2) == ax.Box((0, 0), (4, 5), ax.IndexType.node(2))

def test_box_intersect():
    a = ax.Box((0, 0), (7, 7)); b = ax.Box((4, 2), (11, 5))
    assert a.intersect(b) == ax.Box((4, 2), (7, 5))
    assert a.intersects(b) and not a.intersects(ax.Box((8, 0), (9, 9)))

def test_boxarray_surface():
    ba = _ba2d()
    assert ba.size() == 2 and len(ba) == 2 and ba.num_pts() == 32
    assert ba.get(1) == ax.Box((4, 0), (7, 3))
    assert ba.refine(2).get(0) == ax.Box((0, 0), (7, 7))
    assert ba.coarsen(2).get(1) == ax.Box((2, 0), (3, 1))
    chopped = ax.BoxArray(ax.Box((0, 0), (15, 15))).max_size(8)
    assert chopped.size() == 4 and all(b.length() == (8, 8) for b in chopped.boxes())
    assert chopped.num_pts() == 256

def test_distribution_mapping():
    dm = ax.DistributionMapping().round_robin(5, 2)
    assert dm.processor_map() == [0, 1, 0, 1, 0] and dm.size() == 5 and dm[3] == 1
    dm2 = ax.DistributionMapping([2, 0, 1])
    assert dm2.processor_map() == [2, 0, 1] and dm2 == ax.DistributionMapping([2, 0, 1])

def test_geometry_surface():
    dom = ax.Box((0, 0, 0), (15, 15, 15))
    g = ax.Geometry(dom, ax.RealBox((0.0, 0.0, 0.0), (2.0, 4.0, 4.0)), (1, 0, 0))
    assert g.cell_size() == (0.125, 0.25, 0.25) and g.cell_size(0) == 0.125
    assert g.prob_lo() == (0.0, 0.0, 0.0) and g.prob_hi(2) == 4.0
    assert g.cell_center((0, 0, 0)) == (0.0625, 0.125, 0.125)
    assert g.is_periodic(0) == 1 and g.is_periodic(1) == 0 and g.periodic()
    assert g.periodic_shift((-1, 20, 3)) == (15, 20, 3)
    assert g.domain() == dom

def test_multifab_allocate_and_setval():
    mf = _mf()
    assert mf.local_size() == 2 and mf.n_comp() == 2 and mf.n_grow() == 1
    assert mf.distribution_map().processor_map() == [0, 1]
    assert mf.value(0, (0, 0)) == 0.0
    mf.set_val(2.0)
    assert mf.sum(0) == 64.0 and mf.sum(1) == 64.0
    assert mf.value(1, (7, 3), 1) == 2.0

def test_multifab_scalar_ops_by_component():
    mf = _mf(ncomp=2, ngrow=0)
    mf.set_val(1.0, comp=0); mf.set_val(4.0, comp=1)
    mf.plus(0.5, comp=0, ncomp=1); mf.minus(1.0, comp=1, ncomp=1); mf.mult(3.0, comp=0, ncomp=1)
    assert mf.sum(0) == 32 * 4.5 and mf.sum(1) == 32 * 3.0
    assert mf.max(0) == 4.5 and mf.min(1) == 3.0

def test_multifab_ghost_region():
    mf = _mf(ncomp=1, ngrow=1)
    mf.set_val(3.0, nghost=1)
    assert mf.sum(0, nghost=1) == 216.0
    assert mf.value(0, (-1, -1)) == 3.0
    mf.set_val(1.0)
    assert mf.sum(0) == 32.0 and mf.sum(0, nghost=1) == 32.0 + 40 * 3.0

def test_multifab_copy_and_arithmetic():
    src = _mf(ncomp=2, ngrow=0); dst = _mf(ncomp=2, ngrow=0)
    src.set_val(2.0, comp=0); src.set_val(5.0, comp=1)
    ax.Copy(dst, src, 0, 0, 2)
    assert dst.sum(0) == 64.0 and dst.sum(1) == 160.0
    ax.Add(dst, src, 0, 0, 1); assert dst.sum(0) == 128.0
    ax.Subtract(dst, src, 1, 1, 1); assert dst.sum(1) == 0.0
    ax.Multiply(dst, src, 0, 0, 1); assert dst.sum(0) == 256.0
    off = _mf(ncomp=2, ngrow=0); ax.Copy(off, src, 1, 0, 1)
    assert off.sum(0) == 160.0 and off.sum(1) == 0.0

def test_multifab_reductions():
    mf = _mf(ncomp=1, ngrow=0)
    mf.set_val(0.0)
    mf.set_value(-7.0, 0, (1, 1)); mf.set_value(3.5, 1, (5, 2))
    assert mf.min(0) == -7.0 and mf.max(0) == 3.5 and mf.norm0(0) == 7.0
    assert mf.sum(0) == -3.5

def test_multifab_define_reallocates():
    mf = ax.MultiFab()
    ba = _ba2d(); dm = ax.DistributionMapping().round_robin(2, 4)
    mf.define(ba, dm, 1, 0); mf.set_val(9.0)
    assert mf.sum(0) == 288.0 and mf.box_array() == ba
