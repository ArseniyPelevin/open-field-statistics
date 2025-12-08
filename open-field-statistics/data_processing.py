import inspect

import numpy as np
import pandas as pd


def load_source_data(file):
    """ Load raw data from a CSV file into a DataFrame """
    df = pd.read_csv(
        file,
        sep=None,   # Uses 'csv.Sniffer' for decimal separator,
        # needs python engine
        engine='python',
        # engine='c',  # Needs specified decimal separator
        # parse_dates=[0], date_format='%H:%M:%S.%f',
        names=['time', 'x1', 'x2', 'y1', 'y2', 'z'], header=0,
        index_col=0
        )
    # In case some rows have differring time format, infer format individually.
    # It will take 10 times more time, but won't cause an error
    try:
        df.index = pd.to_datetime(df.index, format='%H:%M:%S.%f')
    except ValueError:
        df.index = pd.to_datetime(df.index, format='mixed')

    return df


def format_timeseries(df):
    ''' Standardize raw data format:
        - Set index to timedeltas since start
        - Replace zeros with NaNs
        - Convert coordinate columns to float type '''

    # Absolute timestamps to timedeltas since start
    df.index = df.index - df.index[0]

    # Replace zeros with NaN (also for interpolation).
    # Important to do it _before_ resampling
    cols = ['x1','x2','y1','y2']
    df[cols] = (df[cols]
                .astype(float)
                .replace(0, np.nan)
                )
    return df

class DataProcessing:
    def __init__(self, analysis):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        self.analysis = analysis
        self.window = analysis.window
        self.params = self.window.settings.params
        self.zoneCoord = analysis.map.zoneCoord
        self.timeParams = analysis.time.timeParams

        self.has_file = False
        self.zones = np.array([])  # List of existing zone numbers
        self.dummy_data = self.make_dummy_data()

    def make_dummy_data(self):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        ''' Make empty data to display table before any file was loaded '''

        return (pd
            .DataFrame(
                data=np.full(shape=(len(self.params['statParams']),
                                    len(self.zones) + 1),  # Whole_field + zones
                             fill_value=''),
                index=pd.MultiIndex.from_product([['Whole_time'],
                                                  self.params['statParams']]),
                columns=(['Whole_field'] + self.zones.tolist())
                )
            )

    def check_data_to_field(self, df):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        ''' Check that loaded data fit current numLasers parameters.
            Return maximum x and y coordinates found in data
            if they exceed the numLasersX and numLasersY, respectively.'''

        max_x = df[['x1', 'x2']].max(axis=None)  # axis=None: over both columns
        max_y = df[['y1', 'y2']].max(axis=None)
        if max_x <= self.params['numLasersX']:
            max_x = 0
        if max_y <= self.params['numLasersY']:
            max_y = 0

        return max_x, max_y

    def process_raw_data(self, df):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        ''' Preprocess raw data independent of time and zone parameters '''

        df = format_timeseries(df)

        cols = ['x1','x2','y1','y2']

#TODO add these parameters to settings
        # Introduce absence_filter: maximum seconds to fill all-zero periods
#TODO How should absent data be treated?
        absence_filter = 500 # self.params['absenceFilter']  # default 5.0 s
        self.params['resamplingInterval'] = 0.3
        self.resample = self.params['resamplingInterval'] # default 0.3 s

        # Resample to specified "resample" parameter (default 0.3 s).
        # Aggregation function is 'mean' for all horizontal activity columns,
        # but it is 'any' for the vertical activity column
        agg_funcs = dict.fromkeys(df.columns, 'mean')
        # agg_funcs['z'] = 'all' # 'any
        df = (df
              .resample(f'{self.resample}s', origin='start')
              .agg(agg_funcs)
            #   .ffill() # Will be forward filling later
              )

        # Important to get total time after resampling
        self.analysis.time.totalTime = df.index[-1].total_seconds()

#TODO mention this behavior in documentation
        # Interpolate missing coordinates
        # First, interpolate all rows where at least one beam is present
        valid = df.loc[:, cols].notna().any(axis=1)
        df.loc[valid, cols] = df.loc[valid, cols].interpolate(method='linear',
                                                              limit_direction='both')

        # Then interpolate short all-missing stretches up to limit
        # Divide limit by 2, because we are closing it from both sides (ffill and bfill)
        limit = int(absence_filter / self.resample / 2) # Limit in number of bins
        df.loc[:, cols] = df.loc[:, cols].interpolate(method='linear', limit=limit,
                                                      limit_direction='both')

#!!! A workaround to skip ambulatory filter for now
        df[['x1_amb', "x2_amb", 'y1_amb', 'y2_amb']] = df[['x1', 'x2', 'y1', 'y2']
                                                          ].copy()

        # Change from original bottom-left coordinates to numpy and qt top-left
        df[['y1', 'y2', 'y1_amb', 'y2_amb']] = self.params['numLasersY'] - \
                                               df[['y1', 'y2', 'y1_amb', 'y2_amb']] + 1

        for amb in ['', '_amb']:
            for xy in ['x', 'y']:
                # Central point of the animal
                df.loc[:, f'{xy}{amb}'] = (df
                                           .loc[:, [f'{xy}1{amb}', f'{xy}2{amb}']]
                                           .mean(axis=1))

                # Lasers are indexed 1-16 and correspond to centers of cells
                # Change to Euclidean coordinates
                df.loc[:, f'{xy}{amb}'] -= 0.5

                # Distance by each axis
                df.loc[:, f'd{xy}{amb}'] = df[f'{xy}{amb}'].diff()

            # Convert to real world distance in cm
            df[f'dx{amb}'] *= (self.params['boxSideX']
                                      / self.params['numLasersX'])
            df[f'dy{amb}'] *= (self.params['boxSideY']
                                      / self.params['numLasersY'])

        # Distance travelled since previous timestamp
        df['dist_total'] = np.hypot(df['dx'], df['dy'])
        df['dist_amb'] = np.hypot(df['dx_amb'], df['dy_amb'])

        # Start of rearing
        df['dz'] = df['z'].diff()
        df['dz'] = df[['z', 'dz']].all(axis=1) # Changed from False to True

        df = df.rename_axis(columns='stats')

        self.df = df

    def pivot_zone_wise(self, df, index):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        df = (df
              .rename(columns={'x': 'time', 'dz': 'rearing_n', 'z': 'rearing_time'})
              .pivot_table(
                  index=index,
                  columns='zone',
                  values=['time', 'dist_total', 'dist_amb',
                          'rearing_n', 'rearing_time'],
                  aggfunc={'time': 'count',
                           'dist_total': 'sum',
                           'dist_amb': 'sum',
                           'rearing_n': 'sum',
                           'rearing_time': 'sum'}
              )
              )

        # Account for occasional one line leftover
        if ('time' in df.columns
                and df.loc[df.index[-1], 'time'].sum() == 1):
            df = df.drop(index=df.index[-1])

        return df

    def get_data(self):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        # List of existing zones (some could have been fully deselected)
        self.zones = np.unique(self.zoneCoord)
        self.zones = self.zones[self.zones > 0]

        # Without loaded file return an empty table
        if not self.analysis.file.hasDataFile:
            return self.make_dummy_data()

        start = self.timeParams['startSelected']
        end = self.timeParams['endSelected']
        period = self.timeParams['period']
        selected_header = f'Selected_time ({start}-{end})'

#TODO mention this behavior in documentation
        # Make periods' index in the format 'period_start-period_end'
        # Periods are relative to the start of Selected_time interval,
        # not the start of Whole_time of recording.
        # End of the last period corresponds to the end of Selected_time
        whole_time = self.df.index[-1].total_seconds()
        selected_time = np.round(end - start, 1)
        periods = zip(np.arange(0, selected_time, period),
                      np.append(np.arange(period, selected_time, period),
                                selected_time), strict=False)
        periods_index = []
        for left, right in periods:
            periods_index.append(f'{left}-{right}')

        start = pd.to_timedelta(start, unit='s')
        end = pd.to_timedelta(end, unit='s')
        period = pd.to_timedelta(period, unit='s')

#TODO mention this behavior in documentation
        # Define zone of each timestamp
        # Zone is determined according to the ambulatory position
        self.df['zone'] = self.zoneCoord[self.df['y_amb'].astype(int),
                                         self.df['x_amb'].astype(int)]

        grouper = pd.Grouper(level='time',
                             freq=period,
                             origin='start',
                             closed='left'
                             )

        # Aggregate data for each period/zone (within Selected_time)
        data = (self.df
                .loc[start:end]
                .pipe(self.pivot_zone_wise, grouper)
                .set_axis(periods_index, axis='index')
                )

        # Aggregate data outside of selected_time
        data.loc['_not_selected'] = (pd
                                     .concat([self.df.loc[:start-f'{self.resample}s'],
                                              self.df.loc[end+f'{self.resample}s':]])
                                     .pipe(self.pivot_zone_wise, None)
                                     .unstack().swaplevel()
                                     )

        data = (pd

                # Add 'Selected_time', 'Whole_time'
                .concat([data,
                         pd.Series(data[data.index != '_not_selected'].sum(),
                                   name='Selected_time').to_frame().T,
                         pd.Series(data.sum(),
                                   name='Whole_time').to_frame().T
                         ])
                .stack(level='stats', future_stack=True)

#TODO mention this behavior in documentation
                # Add 'Whole_field' (including non-selected area)
                .assign(Whole_field=lambda data_: data_.sum(axis=1))
                .unstack().stack(level='zone', future_stack=True)

                # Convert time from row counts (of duration 'resample') to 1 s
                .assign(time=lambda data_: data_.time * self.resample)
                .assign(rearing_time=lambda data_: data_.rearing_time * self.resample)

#TODO mention this behavior in documentation
                # Calculate velocity
                # Velocity is calculated from ambulatory distance
                .assign(velocity=lambda data_: data_.dist_amb / data_.time)
                .unstack().stack(level=0, future_stack=True)

                # Reorder and rename index values for final output
                .reindex(columns=['Whole_field'] + self.zones.tolist(),
                         index=pd.MultiIndex.from_product([
                             ['Whole_time', 'Selected_time'] + periods_index,
                             self.params['statParams']])
                         )

                # Round to 1 decimal, fill NA with 0
                .astype(float)
                .round(decimals=1)
                .fillna(0)

                # Include start and end time into Selected_time header
                .rename(index={'Selected_time': selected_header})
                )

        # Do not show single period which is no less than selected_time
        if abs(selected_time - period.total_seconds()) < 0.5:
            data = data.loc[['Whole_time', selected_header]]
        # Do not show selected_time if it is no less than whole_time
        if abs(whole_time - selected_time) < 0.5:
            data = data.drop(index=selected_header, level=0)

        self.data = data
        return data
