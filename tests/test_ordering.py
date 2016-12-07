"""Column DataTable unit tests."""
from datatables import DataTables, ColumnDT

from . import BaseTest
from .models import User, Address


class OrderingTest(BaseTest):

    """Class defining a test plan for ordering elements."""

    def test_ordering(self):
        """Test if it returns a list with the correct order."""
        user51 = User(name='000_User')
        user52 = User(name='zzz_User')

        self.session.add(user51)
        self.session.add(user52)
        self.session.commit()

        columns = [
            ColumnDT(User.id,),
            ColumnDT(User.name)]

        query = self.session.query().select_from(User)

        # NULLS FIRST
        params = self.create_dt_params(columns,
                                       order=[{"column": 1, "dir": "desc"}])
        rowTable = DataTables(params, query, columns)
        res = rowTable.output_result()

        assert res['data'][0]['1'] == 'zzz_User'

        columns = [
            ColumnDT(User.id,),
            ColumnDT(User.name)]

        # NULLS LAST
        params = self.create_dt_params(columns,
                                       order=[{"column": 1, "dir": "asc"}])

        rowTable = DataTables(params, query, columns)
        res = rowTable.output_result()

        assert res['data'][0]['1'] == '000_User'

        self.session.delete(user51)
        self.session.delete(user52)
        self.session.commit()

    def test_ordering_nulls(self):
        """Test if it returns a list with the correct nulls order."""
        addr51 = Address(description='000_Address')
        addr52 = Address(description='zzz_Address')

        user51 = User(name='000_User', address=addr52)
        user52 = User(name='zzz_User', address=addr51)

        self.session.add(user51)
        self.session.add(user52)
        self.session.commit()

        columns = [
            ColumnDT(User.id,),
            ColumnDT(User.name),
            ColumnDT(Address.description, nulls_order='nullsfirst'),
            ColumnDT(User.created_at)]

        query = self.session.query().select_from(User).join(Address)

        # NULLS FIRST
        params = self.create_dt_params(columns,
                                       order=[{"column": 2, "dir": "desc"}])
        rowTable = DataTables(params, query, columns)
        res = rowTable.output_result()

        if 'error' in res:
            # sqlite3 doesn't support nulls ordering
            assert res['error'].startswith(
                '(sqlite3.OperationalError) near "NULLS"')

        columns = [
            ColumnDT(User.id,),
            ColumnDT(User.name),
            ColumnDT(Address.description, nulls_order='nullslast'),
            ColumnDT(User.created_at)]

        # NULLS LAST
        params = self.create_dt_params(columns,
                                       order=[{"column": 2, "dir": "asc"}])

        rowTable = DataTables(params, query, columns)
        res = rowTable.output_result()

        if 'error' in res:
            # sqlite3 doesn't support nulls ordering
            assert res['error'].startswith(
                '(sqlite3.OperationalError) near "NULLS"')

        self.session.delete(user51)
        self.session.delete(user52)
        self.session.commit()

    def test_ordering_relation(self):
        """Test if it returns a list when ordering a foreign key."""
        addr51 = Address(description='000_Address')
        addr52 = Address(description='zzz_Address')

        user51 = User(name='000_User', address=addr52)
        user52 = User(name='zzz_User', address=addr51)

        self.session.add(user51)
        self.session.add(user52)
        self.session.commit()

        columns = [
            ColumnDT(User.id,),
            ColumnDT(User.name),
            ColumnDT(Address.description),
            ColumnDT(User.created_at)]

        query = self.session.query().select_from(User).join(Address)

        # NULLS FIRST
        params = self.create_dt_params(columns,
                                       order=[{"column": 2, "dir": "desc"}])
        rowTable = DataTables(params, query, columns)
        res = rowTable.output_result()

        assert res['data'][0]['1'] == '000_User'
        assert res['data'][0]['2'] == 'zzz_Address'

        columns = [
            ColumnDT(User.id,),
            ColumnDT(User.name),
            ColumnDT(Address.description),
            ColumnDT(User.created_at)]

        # NULLS LAST
        params = self.create_dt_params(columns,
                                       order=[{"column": 2, "dir": "asc"}])

        rowTable = DataTables(params, query, columns)
        res = rowTable.output_result()

        assert res['data'][0]['1'] == 'zzz_User'
        assert res['data'][0]['2'] == '000_Address'

        self.session.delete(user51)
        self.session.delete(user52)
        self.session.commit()
